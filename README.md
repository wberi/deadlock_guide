<div align="center">
  <img src="assets/deadlock_logo.png" alt="Deadlock Strategy Guide Logo" width="110" />

  <h1>Deadlock Strategy Guide</h1>

  <p>
    LLM, NLP és ontológia alapú asszisztens a <strong>Deadlock</strong> című videójátékhoz.
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
    <img src="https://img.shields.io/badge/Ollama-qwen3%3A14b-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama" />
    <img src="https://img.shields.io/badge/spaCy-NLP-09A3D5?style=for-the-badge&logo=spacy&logoColor=white" alt="spaCy" />
    <img src="https://img.shields.io/badge/RDF%20%2F%20SPARQL-Ontology-5B4638?style=for-the-badge" alt="RDF / SPARQL" />
  </p>
</div>

---

## Tartalomjegyzék

- [Projekt leírás](#projekt-leírás)
- [Működés](#működés)
- [Főbb funkciók](#főbb-funkciók)
- [Előfeltételek](#előfeltételek)
- [Telepítés és futtatás](#telepítés-és-futtatás)

---

## Projekt leírás

A projekt célja egy chatbot létrehozása, amely a Deadlock című videójátékkal kapcsolatos kérdéseket válaszol meg természetes nyelven egy, a játékkal kapcsolatos információkat tartalmazó ontológia alapján.

## Működés
A program a webes chatfelületen kapott kérdést a betöltött ontológia alapján analizálja, kinyerve belőle a megemlített entitásokat, majd az így kapott információkat felhasználva egy LLM hívással SPARQL lekérdezést generál. A feltett kérdés és generált lekérdezés szintaktikai és szemantikus ellenőrzése után a lekérdezést lefuttatja, ennek eredményét pedig egy újabb LLM hívással természetes nyelvre fordítja. 

## Főbb funkciók

- **Hősök jellemzése** képességeik és betöltött szerepük alapján.
- **Tárgyajánlás** különböző szituációkra, ellenfelekre.
- **Stratégiák értelmezése** játékbeli helyzetek alapján.

## Előfeltételek

A telepítéshez és futtatáshoz az alábbiakra lesz szükség:

- **Python 3.10+**
- **Ollama** helyben telepítve és futtatva az alapértelmezett `http://localhost:11434` címen
- **Aktív internetkapcsolat az első indításhoz** *(a szemantikus gyorsítótár ekkor tölti le a `cross-encoder/stsb-roberta-base` modellt)*

## Telepítés és futtatás

### 1. Nyelvi modell letöltése

Szükség lesz a lekérdezés- és válaszgeneráláshoz szükséges Ollama modellre:

```bash
ollama pull qwen3:14b
```

### 2. Virtuális környezet létrehozása

Létre kell hozni egy virtuális környezetet a projekt gyökérkönyvtárában:

**Linux / macOS:**
```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows:**
```cmd
python -m venv .venv
.venv\Scripts\activate
```

### 3. Függőségek telepítése

Telepíteni kell a szükséges könyvtárakat és spaCY modellt:

```bash
pip install streamlit httpx spacy rdflib sentence-transformers
python -m spacy download en_core_web_lg
```

### 4. Alkalmazás indítása

Ha fut az Ollama szolgáltatás a háttérben, akkor az `app.py` könyvtárából elindítható a Streamlit felület:

```bash
streamlit run app.py
```

Az alkalmazás alapértelmezettként a `http://localhost:8501` címen érhető el.
