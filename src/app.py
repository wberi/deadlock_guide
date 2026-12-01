import json
import time
import streamlit as st
import chatmodel
from query_cache import QueryItem, QueryCache
from utils import BASE_URL, BASE_DIR, load_text
from nlp_pipeline import load_kb_and_nlp, correct_entities
from sparql import get_valid_names, answer_question

st.set_page_config(
    page_title="Deadlock Strategy Guide",
    page_icon="assets/deadlock_logo.png",
    layout="centered",
)

#init app reqs
def init_pipeline():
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

    return (
        kb_graph,
        nlp_pipeline,
        valid_names,
        schema_summary,
        cache,
        client,
        answer_prompt,
        query_prompt
    )

#define and declare vars
(
    kb_graph,
    nlp_pipeline,
    valid_names,
    schema_summary,
    cache,
    client,
    answer_prompt,
    query_prompt,
) = init_pipeline()

#title
st.image("assets/deadlock_title.png")
st.title("Strategy Guide")

#store avatars
AVATARS = {
    "user": "assets/user_icon.png",
    "assistant": "assets/bot_icon.png",
}

#load chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

#render conversation
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=AVATARS[msg["role"]]):
        st.markdown(msg["content"])
        if "elapsed" in msg:
            st.caption(f"Answered in {msg['elapsed']:.2f}s")

#new user input
if prompt := st.chat_input("Ask a question about Deadlock..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        with st.spinner("Asking the patrons..."):
            start = time.time()
            try:
                normalized_question = correct_entities(nlp_pipeline, prompt)
                print(normalized_question)
                answer = answer_question(
                    client,
                    nlp_pipeline,
                    kb_graph,
                    cache,
                    valid_names,
                    schema_summary,
                    answer_prompt,
                    query_prompt,
                    normalized_question,
                )
                elapsed = time.time() - start
                st.markdown(answer)
                st.caption(f"Answered in {elapsed:.2f}s")
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "elapsed": elapsed}
                )
            except Exception as exc:
                st.error(f"Error: {exc}")