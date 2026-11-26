import spacy
import rdflib
from utils import BASE_DIR, load_text, camel_case_split

#get entities from graph
def load_entities(graph: rdflib.Graph) -> list[dict[str, str]]:
    patterns = []
    seen = set()
    entity_query = load_text(BASE_DIR / "queries" / "get_entities.rq")

    for row in graph.query(entity_query):
        uri = graph.qname(row.entity)
        name = row.type.split("#")[-1]
        label = camel_case_split(name)
        text = str(row.label)

        name = (label, text.lower(), uri)
        if name not in seen:
            seen.add(name)
            patterns.append({"label": label, "pattern": text, "id": uri})

    return patterns

#get schema pattern with query
def load_schema_pattern(graph: rdflib.Graph, query: str, label: str):
    patterns = []
    seen_names = set()

    for row in graph.query(query):
        uri = graph.qname(row.uri)
        name = row.uri.split("#")[-1]

        #create multiple patterns for each name
        possible_names = {name, camel_case_split(name)}
        if row.label:
            possible_names.add(str(row.label))

        for name in possible_names:
            current = (label, name.lower(), uri)
            if current not in seen_names:
                seen_names.add(current)
                patterns.append({"label": label, "pattern": name, "id": uri})

    return patterns

#get classes
def load_classes(graph: rdflib.Graph) -> list[dict[str, str]]:  
    class_query = load_text(BASE_DIR / "queries" / "get_classes.rq")
    return load_schema_pattern(graph, class_query, "ONTOLOGY_CLASS")

#get object properties
def load_obj_props(graph: rdflib.Graph) -> list[dict[str, str]]:
    obj_prop_query = load_text(BASE_DIR / "queries" / "get_obj_props.rq")
    return load_schema_pattern(graph, obj_prop_query, "OBJECT_PROPERTY")

#get data properties
def load_data_props(graph: rdflib.Graph) -> list[dict[str, str]]:
    data_prop_query = load_text(BASE_DIR / "queries" / "get_data_props.rq")
    return load_schema_pattern(graph, data_prop_query, "DATA_PROPERTY")

#build fuzzy tokens based on text length
def build_fuzzy_token_pattern(text: str, is_multi_token: bool = False) -> dict:
    if len(text) < 3:
        return {"LOWER": text}
    if len(text) < 5:
        if is_multi_token: #multi token words that are short (lady, geist, danny, grey, talon) should still be checked
            return {"LOWER": {"FUZZY2": text}, "IS_STOP": False}
        return {"LOWER": text}
    if len(text) < 8:
        return {"LOWER": {"FUZZY1": text}, "IS_STOP": False}
    return {"LOWER": {"FUZZY2": text}, "IS_STOP": False}

# Load spacy and rdf, get patterns
def load_kb_and_nlp(ttl_path: str):
    # load kb
    graph = rdflib.Graph()
    graph.parse(ttl_path, format="turtle")

    # load spacy
    nlp = spacy.load("en_core_web_lg", disable=["ner"])

    #get entity  and schema patterns
    entity_patterns = load_entities(graph)
    schema_patterns = (
        load_classes(graph)
        + load_obj_props(graph)
        + load_data_props(graph)
    )

    #build fuzzy patterns
    fuzzy_entity_patterns = []
    for p in entity_patterns:
        tokens = nlp.make_doc(p["pattern"].lower())
        is_multi = len(tokens) > 1
        fuzzy_entity_patterns.append({
            "label": p["label"],
            "pattern": [build_fuzzy_token_pattern(t.text, is_multi) for t in tokens],
            "id": p["id"],
        })

    #lemmatize
    lemma_patterns = []
    for p in schema_patterns:
        tokens = nlp.make_doc(p["pattern"].lower()) 
        lemma_patterns.append({
            "label": p["label"],
            "pattern": [{"LEMMA": {"IN": [t.lemma_, t.lemma_.lower()]}} for t in tokens],
            "id": p["id"],
        })

    # load patterns
    ruler = nlp.add_pipe("entity_ruler", config={"phrase_matcher_attr": "LOWER"})
    ruler.add_patterns(entity_patterns + schema_patterns + lemma_patterns + fuzzy_entity_patterns)

    # multi-word entities into single tokens
    nlp.add_pipe("merge_entities")

    return graph, nlp


# extract entities from a question with spacy
def extract_entities(nlp,  question: str) -> list[dict]:
    doc = nlp(question)

    return [
        {
            "mention": ent.text,
            "type": ent.label_,
            "uri": ent.ent_id_,
        }
        for ent in doc.ents
        if ent.ent_id_
    ]

#get unmapped terms from question
def extract_unmapped_terms(nlp, question: str) -> list[str]:
    doc = nlp(question)

    return [
        token.lemma_.lower()
        for token in doc
        if token.pos_ in {"NOUN", "PROPN"}
        and not token.is_stop
        and not token.ent_id_
    ]

#mask entities for better cache detection
def mask_entities(nlp, question: str) -> str:
    masked_question = question
    doc = nlp(masked_question)

    for ent in doc.ents:
        masked_question = masked_question.replace(ent.text, ent.label_.upper())

    return masked_question

#correct entity name typos for correct answers
def correct_entities(nlp, question: str) -> str:
    doc = nlp(question)
    corrected_question = question

    for ent in doc:
        if ent.ent_id_:
            clean_name = camel_case_split(ent.ent_id_.split(":", 1)[-1])
            corrected_question = corrected_question.replace(ent.text, clean_name)

    return corrected_question