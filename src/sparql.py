import re
import rdflib
from rdflib.plugins.sparql.parser import parseQuery
import chatmodel
from query_cache import QueryItem, QueryCache
from utils import MAX_ATTEMPTS, QUERY_LIMIT
from nlp_pipeline import extract_unmapped_terms, mask_entities, extract_entities
import json
from utils import BASE_URL, BASE_DIR, load_text

#call LLM to translate natural language to SPARQL
def generate_sparql(
    client: chatmodel.ChatModel,
    entities: list[dict],
    nlp,
    cached_item: QueryItem | None,
    schema_summary,
    sys_prompt: str,
    question: str,
    feedback: str
):
    #get unmapped terms to help filter unrelated questions
    unmapped = extract_unmapped_terms(nlp, question)

    #user prompt base
    user_prompt = f"""
    ### TARGET QUESTION: {question}
    ### EXTRACTED ENTITIES: {entities}
    ### UNMAPPED TERMS (NOT IN ONTOLOGY): {unmapped}
    ### ONTOLOGY SCHEMA: {schema_summary}
    ### PREVIOUS ATTEMPT FEEDBACK {feedback}
    """

    #generate extra query if question in cache
    if cached_item:
        user_prompt += f"""
        ### QUESTION DETECTED IN CACHE! USE QUERY BASE!
        ### SIMILIAR QUESTION {cached_item.question}
        ### QUERY BASE {cached_item.query}
        """

    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_prompt},
    ]

    return client.generate_query(messages)

#filter markdown from sql response
def clean_sparql_response(raw: str) -> str:
    cleaned = re.sub(r"^```(?:sparql)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE).strip()
    return cleaned

#generate clearer results for answer llm call
def query_results_to_text(graph: rdflib.Graph, result) -> str:
    if result.type == "ASK":
        return str(result.askAnswer)

    #get headers
    headers = " | ".join(str(v) for v in result.vars)

    #restrict result length
    rows = list(result)[:QUERY_LIMIT]

    formatted = []

    for row in rows:
        vals = [
            graph.qname(val) if isinstance(val, rdflib.URIRef) else str(val)
            for val in row
        ]
        formatted.append(" | ".join(vals))

    output = f"{headers}\n" + "\n".join(formatted)

    #output turncation warning to llm
    if len(result) > QUERY_LIMIT:
        output += f"\n(Results truncated to {QUERY_LIMIT} items.)"

    return output

#get valid entity names from ontology
def get_valid_names(graph: rdflib.Graph) -> set[str]:
    names = {"rdf:type"}

    for uri in set(graph.predicates()) | set(graph.all_nodes()):
        if isinstance(uri, rdflib.URIRef):
            try:
                names.add(graph.qname(uri))
            except Exception:
                pass
    
    return names

#get unknown terms from generated query (used AI for regex)
def validate_query_terms(valid_names: set[str], query: str) -> str | None:
    cleaned = re.sub(r"<[^>]*>|\"[^\"]*\"|'[^']*'", "", query)
    used_terms = set(re.findall(r"\bdl:[a-zA-Z_][\w-]*\b", cleaned))
    unknown = sorted(used_terms - valid_names)

    if unknown:
        return f"UNKNOWN_ONTOLOGY_TERMS: {', '.join(unknown)}"
    
    return None

#find errors in SPARQL and try to execute
def try_execute_sparql(
    client: chatmodel.ChatModel,
    graph: rdflib.Graph,
    valid_names,
    nlp,
    entities: list[dict],
    cache: QueryCache,
    schema_summary,
    sys_prompt: str,
    question: str,
):
    prev_attempt_feedback = ""
    feedback = ""
    result = ""
    prev_query = ""
    ask_type = False
    cached_item = cache.get_item(mask_entities(nlp, question)) #match masked question in cache

    #attempt to generate query
    for attempt in range(MAX_ATTEMPTS):
        prompt_question = question

        #attach feedback if there was any
        if feedback:
            prev_attempt_feedback = f"""
            ### PREVIOUS ATTEMPT FAILED! 
            ### PREVIOUS ATTEMPT FEEDBACK: {feedback} 
            ### PREVIOUS ATTEMPT QUERY: {prev_query}
            ### WRITE A SIMPLER, VALID SPARQL QUERY BASED ON FEEDBACK INFROMATION!
            """

        #generate query
        query = generate_sparql(
            client=client,
            entities=entities,
            nlp=nlp,
            cached_item=cached_item,
            schema_summary=schema_summary,
            sys_prompt=sys_prompt,
            question=prompt_question,
            feedback=prev_attempt_feedback
        ).strip()

        #clean it
        query = clean_sparql_response(query)

        #detect out of scope question
        if query.upper() == "OUT_OF_SCOPE":
            return "There are no results for this query."

        #save previous query for feedback        
        prev_query = query

        #check for general error
        try:
            parseQuery(query)
        except Exception as exc:
            feedback = f"The query is not valid SPARQL: {exc}"
            continue

        #check for correct syntax and prefix
        normalized = query.lstrip().upper()
        if not normalized.startswith(("SELECT", "ASK", "PREFIX")):
            feedback = "Query must begin with PREFIX, SELECT, or ASK."
            continue

        term_error = validate_query_terms(valid_names, query)
        if term_error:
            feedback = term_error
            continue

        #check for no results
        try:
            result = graph.query(query)

            ask_type = (result.type == "ASK")

            result_length = len(result)
            if result_length == 0:
                feedback = "The query was valid but returned no results. Check the schema terms, entity IRIs, and filters."
            else:
                break
        except Exception as exc:
            result = None
            feedback = f"The query failed during execution: {exc}"
            continue

    print(query)
    #confirm no results (this can be a valid answer!)
    if result is None or (not ask_type and len(result) == 0):
        return "There are no results for this query."

    #increase cache item value
    if cached_item:
        cached_item.value += 1

    #clean result and add question to cache (QueryCache.add_item returns early if question is already in the cache)
    result = query_results_to_text(graph, result)
    cache.add_item(QueryItem(question, query))

    return result

#get SPARQL results and call LLM to turn it into readable text
def answer_question(
        client: chatmodel.ChatModel,
        nlp,
        graph: rdflib.Graph,
        cache: QueryCache,
        valid_names,
        schema_summary,
        answ_prompt: str,
        query_prompt: str,
        question: str
    ):
    #get entities
    entities = extract_entities(nlp, question)
    print(entities)

    #get query result
    query_result = try_execute_sparql(client, graph, valid_names, nlp, entities, cache, schema_summary, query_prompt, question)

    #create user prompt
    user_prompt = f"""
    ### QUESTION: {question}
    ### QUERY RESULTS: {query_result}
    """

    messages = [
        {"role": "system", "content": answ_prompt},
        {"role": "user", "content": user_prompt},
    ]

    response = client.generate_answer(messages)
    return response