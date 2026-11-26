import json
import time
import rdflib
import chatmodel
from query_cache import QueryItem, QueryCache
from utils import BASE_URL, BASE_DIR, load_text
from nlp_pipeline import load_kb_and_nlp, extract_entities, correct_entities
from sparql import get_valid_names, try_execute_sparql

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

if __name__ == "__main__":
    #load graph, pipeline, valid names
    kb_graph, nlp_pipeline = load_kb_and_nlp("./ontology/deadlock_kb.ttl")
    valid_names = get_valid_names(kb_graph)

    #load schema summary
    with open("./ontology/schema_summary.json", encoding="utf-8") as f:
        schema_summary: list[str] = json.load(f)

    #create cache and load pre-cached values
    cache = QueryCache()
    with open(BASE_DIR / "queries" / "pre_cached_queries.json", "r", encoding="utf-8") as f:
        questions = json.load(f)
    for q in questions:
        item = QueryItem(q["question"], load_text(BASE_DIR / "queries" / q["query_path"]), 0, 10)
        cache.pre_cache_item(item)

    #load llm
    client = chatmodel.ChatModel(base_url=BASE_URL, key="ollama")

    #load prompts
    answer_prompt = load_text(BASE_DIR / "prompts" / "answer_system_prompt.txt")
    query_prompt = load_text(BASE_DIR / "prompts" / "query_system_prompt.txt")

    #main loop
    while True:
        question = input("> ")

        if(question == "exit"):
            print("Bye!")
            break

        start = time.time()
        
        try:
            answer = answer_question(client, nlp_pipeline, kb_graph, cache, valid_names, schema_summary, answer_prompt, query_prompt, correct_entities(nlp_pipeline, question))
        except Exception as exc:
            print(f"Error: {exc}")
            continue

        print(answer)

        end = time.time()
        length = end - start
        print("Answer took %.2f seconds!" %(length))