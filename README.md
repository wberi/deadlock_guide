<div align="center">

  <h1>Deadlock Strategy Guide</h1>
  
  <p>
    LLM, NLP és ontológia alapú asszisztens a Deadlock című videójátékhoz.
  </p>
</div>

<br />

# Tartalom

- [Projekt leírás](#about-the-project)
- [Működés](#how-it-works)
- [Projekt telepítése](#getting-started)
  * [Előfeltételek](#prerequisites)
  * [Telepítés](#installation)
  
<!-- About The Project -->
## Projekt leírás
A projekt célja egy chatbot létrehozása, amely a Deadlock című videójátékkal kapcsolatos kérdéseket válaszol meg természetes nyelven egy, a játékkal kapcsolatos infromációkat tartalmazó ontológia alapján.

<!-- How It Works -->
A program a webes chatfelületen kapott kérdést a betöltött ontológia alapján analizálja, kinyerve belőle a megemlített entitásokat, majd az így kapott információkat felhasználva egy LLM hívással SPARQL lekérdezést generál. A feltett kérdés és generált lekérdezés szintaktikai és szemantikus ellenőrzése után a lekérdezést lefuttatja, ennek eredményét pedig egy újabb LLM hívással természetes nyelvre fordítja. 

<!-- Features -->
### Főbb funkciók

- Hősök jellemzése képességeik és betöltött szerepük alapján
- Tárgyak ajánlása különböző szituációkra
- Játékbeli szituációk és stratégiák alapszintű ismerete


<!-- Getting Started -->
## Telepítés megkezdése

<!-- Prerequisites -->
### Előfeltételek

<!-- Installation -->
### Telepítés
