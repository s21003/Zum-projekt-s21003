# Projekt końcowy ZUM 2026/2027

To repozytorium rozwijasz przez cały semestr. Górna część tego pliku mówi, jak pracować. Dolna część to dokumentacja Twojego projektu, którą uzupełniasz w kolejnych zadaniach.

## Jak pracować z tym repozytorium

### Co robisz

Przeprowadzasz jeden wiarygodny eksperyment nadzorowanej klasyfikacji jednolabelowej. Każdy przykład ma dokładnie jedną klasę docelową. Pracujesz na tekście, obrazie, audio albo danych multimodalnych. Projekt jest indywidualny.

Projekt ma trzy poziomy:
1. **Poziom A. Punkt odniesienia.** Prosty, sensowny baseline.
2. **Poziom B. Podejście pretrained.** Co najmniej jedno podejście pretrained. Dobrym pierwszym krokiem jest zamrożony encoder i prosty klasyfikator. Fine tuning nie jest obowiązkowy.
3. **Poziom C. Jedno uzasadnione rozszerzenie.** Odpowiada na to samo pytanie projektu i nie zmienia zmiennej docelowej ani problemu klasyfikacyjnego.

Pełne zasady są w pliku [PROJECT_RULES.md](PROJECT_RULES.md). Przeczytaj je przed zgłoszeniem tematu.

### Od czego zacząć

1. Utwórz własne repozytorium z tego szablonu: wybierz „Use this template”, a następnie „Create a new repository”.
2. Nazwij repozytorium `ZUM_2026_ImięNazwisko`.
3. Repozytorium może być publiczne albo prywatne. Jeśli jest prywatne, dodaj konto prowadzącej wskazane na platformie kursu. Jeśli Twoje dane zawierają informacje osobowe albo wrażliwe, przeczytaj najpierw zasadę o prywatności w [zasadach projektu](PROJECT_RULES.md).
4. Przeczytaj [instrukcję zgłoszenia tematu](assignments/00_topic_submission.md) i zgłoś temat.

### Kolejność i terminy

Wszystkie terminy przypadają w niedzielę o godzinie 23:59. Wszystko oddajesz na platformie kursu.

| Etap | Instrukcja | Termin | Punkty | Co oddajesz |
|---|---|---|---|---|
| Zgłoszenie tematu | [00_topic_submission.md](assignments/00_topic_submission.md) | 18 października 2026 | 0, obowiązkowe | wypełniony szablon zgłoszenia |
| Zadanie 1 | [01_data_and_protocol.md](assignments/01_data_and_protocol.md) | 8 listopada 2026 | 15 | link do repozytorium i tag `task-1` |
| Akceptacja artykułu spoza listy | [scientific_paper_review.md](assignments/scientific_paper_review.md) | 22 listopada 2026 | 0, obowiązkowe dla źródeł spoza listy | pełny opis bibliograficzny oraz DOI albo oficjalny link |
| Zadanie 2 | [02_baseline.md](assignments/02_baseline.md) | 29 listopada 2026 | 15 | link i tag `task-2` |
| Artykuł naukowy | [scientific_paper_review.md](assignments/scientific_paper_review.md) | 6 grudnia 2026 | 10, poza projektem | plik PDF albo Markdown |
| Zadanie 3 | [03_pretrained.md](assignments/03_pretrained.md) | 20 grudnia 2026 | 20 | link i tag `task-3` |
| Zadanie 4 | [04_extension.md](assignments/04_extension.md) | 17 stycznia 2027 | 20 | link i tag `task-4` |
| Zadanie 5 | [05_final_evaluation.md](assignments/05_final_evaluation.md) | 31 stycznia 2027 | 30 | link oraz tagi `final-freeze` i `task-5` |

Projekt jest wart 100 punktów. Artykuł jest osobnym zadaniem za 10 punktów.

### Final test w skrócie

1. Final test wydzielasz w Zadaniu 1 i od razu go zamrażasz.
2. Do końca Zadania 4 nie uruchamiasz na nim żadnego modelu. Wszystkie porównania i wybór systemu robisz na validation.
3. W Zadaniu 5 wybierasz dokładnie jeden finalny system, zapisujesz go w `final_system.md` i tworzysz tag `final-freeze`.
4. Nie trenujesz systemu ponownie na `train + validation` ani na żadnym większym zbiorze.
5. Dopiero potem uruchamiasz final test, jeden raz, tylko dla tego systemu. Wynik testu nie może zmienić systemu.

Szczegóły są w [zasadach projektu](PROJECT_RULES.md), w części „Zasady final test”.

### Tagi Git

Każde oddanie wskazuje commit oznaczony tagiem. Oceniamy stan repozytorium z tego commita.

```bash
git add .
git commit -m "Zadanie 1: protokół i podział danych"
git tag -a task-1 -m "Zadanie 1"
git push origin main
git push origin task-1
```

Polecenie `git ls-remote --tags origin` pokazuje, czy tag jest już na GitHub. Tag możesz też utworzyć na stronie GitHub w zakładce Releases. Nie przesuwaj i nie usuwaj tagów po oddaniu.

### Gdzie co zapisujesz

| Miejsce | Co tam trafia |
|---|---|
| `README.md`, część dolna | dokumentacja projektu |
| `notebooks/` | notebooki kolejnych etapów |
| `src/` | kod wspólny dla notebooków (opcjonalnie) |
| `splits/` | identyfikatory przykładów train, validation i final test ([opis formatu](splits/README.md)) |
| `results/` | metryki i predykcje na validation, dziennik eksperymentów, wynik final test (dopiero po `final-freeze`); [opis układu](results/README.md) |
| `final_system.md` | zapis finalnego systemu (Zadanie 5); [szablon](templates/final_system_template.md) |
| `data/sample/` | mała próbka danych, jeśli licencja i zasady prywatności na to pozwalają |
| `templates/` | szablony do skopiowania |

### Czego nie wrzucasz

* pełnych zbiorów danych;
* dużych wag modeli i checkpointów (przechowujesz je poza repozytorium i opisujesz, gdzie są);
* danych, próbek ani identyfikatorów umożliwiających identyfikację osób;
* haseł, tokenów i kluczy API;
* plików tymczasowych środowiska.

Plik `.gitignore` blokuje typowe przypadki, ale to Ty odpowiadasz za zawartość repozytorium.

### Jak oceniamy

Liczy się poprawność metodologiczna, uzasadnienie decyzji i jakość analizy. Wysokość wyniku nie jest sama w sobie kryterium. Projekt z niższym F1, wykonany poprawnie i dobrze przeanalizowany, może dostać więcej punktów niż projekt z bardzo wysokim wynikiem uzyskanym przy wycieku danych. Kryteria każdego zadania są w jego instrukcji, a rubryka ogólna w [zasadach projektu](PROJECT_RULES.md).

---

# Dokumentacja projektu

Uzupełniaj sekcje w zadaniach podanych w nawiasach. Zastępuj teksty w nawiasach kwadratowych.

## Informacje ogólne

* Tytuł: Porównanie prostych cech barwnych i modelu pretrained w rozpoznawaniu chorób liści fasoli
* Autor: Dominik Kamiński
* Modalność: obraz (RGB, 500x500 px)
* Problem klasyfikacji: Nadzorowana klasyfikacja jednolabelowa do 3 klas (angular_leaf_spot, bean_rust, healthy)

## Problem i pytanie eksperymentalne (Zadanie 1)

Celem projektu jest nadzorowana, jednolabelowa klasyfikacja zdjęć liści fasoli do 3 klas: `angular_leaf_spot`, `bean_rust` oraz `healthy`.

- **Pytanie eksperymentalne:** Czy cechy z zamrożonego modelu `MobileNetV3 Small` (ImageNet-1K) z regresją logistyczną pozwalają uzyskać wyższy wynik `macro-F1` niż punkt odniesienia (baseline) oparty na histogramach barw HSV i regresji logistycznej?
- **Pytanie badawcze (Poziom C):** Czy augmentacja zbioru treningowego pojedynczym odbiciem poziomym (horizontal flip) poprawia wynik `macro-F1` modelu `MobileNetV3 Small` na nienaruszonym zbiorze walidacyjnym?

## Dane i licencja (Zadanie 1)

**Źródło:** Zbiór *Beans* (`AI-Lab-Makerere/beans`) autorstwa Makerere University i NARL (Uganda).
- **Licencja:** MIT.
- **Pobieranie:** Skrypt `audit_and_freeze.py` przez bibliotekę `datasets`.
- **Liczba próbek:** 1295 zdjęć RGB 500x500 px (432 `angular_leaf_spot`, 436 `bean_rust`, 427 `healthy`).
- **Etykietowanie:** Diagnozy polowe agronomów z NaCRRI.
- **Wyniki audytu:** 0 braków w surowych danych źródłowych (`image is None`, `labels is None`), 0 uszkodzonych obrazów (`PIL.Image.verify()`), 0 duplikatów MD5, 0 wycieków między podziałami (pHash <= 2).
- **Próbka danych:** 6 przykładowych obrazów (po 2 na klasę ze zbioru `train`) w `data/sample/`.
- **Ograniczenia i prywatność:** Brak identyfikatorów roślin (`plant_id`). Dane publiczne, brak danych wrażliwych.

## Protokół (Zadanie 1)

* Jednostka generalizacji: Pojedyncze zdjęcie liścia w warunkach polowych (brak identyfikatorów krzaków plant_id w metadanych wymusza generalizację na poziomie obrazu).
* Podział: Oficjalny podział benchmarkowy autorów zbioru (zgodny z TFDS i Hugging Face). Zapewnia pełną porównywalność z literaturą oraz zachowuje naturalny balans klas w każdym segmencie.
* Metryka główna i pomocnicze: Główna: `macro-F1` (traktuje każdą klasę z jednakową wagą i penalizuje pomijanie trudniejszych stadiów chorób). Pomocnicze: `accuracy` oraz F1 per klasa (pozwalają ocenić ogólny odsetek poprawnych diagnoz i specyfikę błędów dla danej choroby).
* Seed: 42
* Final test: zamrożony w commicie z tagiem `task-1`, identyfikatory w `splits/final_test_ids.txt`. Całkowita izolacja zbioru testowego zapobiega wyciekowi danych (data leakage) i optymalizacji hiperparametrów pod zbiór końcowy.

| Zbiór | Liczba przykładów | Liczba niezależnych jednostek |
|---|---|---|
| train | 1034 | 1034 |
| validation | 133 | 133 |
| final test | 128 | 128 |

## Wyniki (Zadania 2 do 5)

Wyniki na validation:

| Podejście | Zadanie | Metryka główna | Metryki pomocnicze | Czas i sprzęt | Uwagi |
|---|---|---|---|---|---|
| Trivial baseline | 2 | `macro-F1 = 0.1685` | `acc = 0.3383` (F1: 0.00 / 0.51 / 0.00) | 0.006 s, PC (Ryzen 7 5700X, 32 GB RAM) | `DummyClassifier(most_frequent)` – zawsze wskazuje `bean_rust`. |
| Baseline | 2 | `macro-F1 = 0.7428` | `acc = 0.7444` (F1: `als=0.6588`, `rust=0.7473`, `healthy=0.8222`) | 83.31 s, PC (Ryzen 7 5700X, 32 GB RAM) | Histogramy HSV (32 cechy) + `StandardScaler` + `LogisticRegression(C=0.1)` w `Pipeline`. |
| Podejście pretrained | 3 | `macro-F1 = 0.9401` | `acc = 0.9398` (F1: `als=0.9318`, `rust=0.9111`, `healthy=0.9773`) | 35.2 s, PC CPU (Ryzen 7 5700X, 32 GB RAM, 15.6 MB peak) | Zamrożony `MobileNetV3 Small` (`avgpool`, 576 cech) + `StandardScaler` + `LogisticRegression(C=0.05)` (5-fold CV na `train`). |
| Rozszerzenie | 4 | | | | |

### Macierz pomyłek i analiza błędów – Baseline (Zadanie 2, validation)

Macierz pomyłek dla `baseline_hsv_logreg` na zbiorze `validation` (34 błędy na 133 przykłady):

| Rzeczywista \ Predykcja | `angular_leaf_spot` | `bean_rust` | `healthy` |
|---|---|---|---|
| `angular_leaf_spot` | **28** | 8 | 8 |
| `bean_rust` | 10 | **34** | 1 |
| `healthy` | 3 | 4 | **37** |

**Przegląd 5 najbardziej pewnych błędów modelu i hipotezy przyczyn:**
1. `validation_0022` (prawda: `angular_leaf_spot`, predykcja: `healthy`, `p=0.9903`) i `validation_0009` (prawda: `angular_leaf_spot`, predykcja: `healthy`, `p=0.9800`) – wczesne stadium choroby z pojedynczymi, drobnymi plamami; globalny histogram HSV jest zdominowany przez zieleń zdrowej blaszki liściowej i tła.
2. `validation_0020` (prawda: `angular_leaf_spot`, predykcja: `healthy`, `p=0.9170`) i `validation_0025` (prawda: `angular_leaf_spot`, predykcja: `healthy`, `p=0.8981`) – globalna reprezentacja gubi strukturę przestrzenną, a silne nasłonecznienie przesuwa jasność (V) i nasycenie (S) plam w stronę refleksów na zdrowych liściach.
3. `validation_0105` (prawda: `healthy`, predykcja: `bean_rust`, `p=0.8246`) – obecność brązowo-rdzawej gleby lub suchych łodyg w tle kadru (histogram zlicza wszystkie piksele bez segmentacji liścia od tła).

### Podejście pretrained i analiza błędów – MobileNetV3 Small (Zadanie 3, validation)

- **Cel / dane pretrainingowe:** nadzorowana klasyfikacja obrazów na ImageNet-1K (`MobileNet_V3_Small_Weights.DEFAULT`).
- **Architektura i cechy:** zamrożony encoder `MobileNetV3 Small` (`requires_grad = False`, `eval()`), 576 cech po `avgpool` (`classifier = Identity()`) + `StandardScaler` + `LogisticRegression(C=0.05)` (5-fold CV na `train`, bez `final_test`).
- **Licencja wag / ograniczenia:** wejście zgodne z transformacjami wag (RGB); licencja wag i pełny model card do weryfikacji w dokumentacji `torchvision` / źródle wag.
- **Porównanie vs baseline HSV:** `+0.1973` `macro-F1` (`0.7428` → `0.9401`), krótszy czas (`83.31 s` → `35.2 s`). Zysk głównie na `healthy` (0 fałszywych `healthy` dla `angular_leaf_spot`, 1 dla `bean_rust`); główne błędy zostają na pograniczu `angular_leaf_spot` ↔ `bean_rust` (6 pomyłek).

Macierz pomyłek dla `mobilenet_v3_small_frozen_logreg` na zbiorze `validation` (8 błędów na 133 przykłady):

| Rzeczywista \ Predykcja | `angular_leaf_spot` | `bean_rust` | `healthy` |
|---|---|---|---|
| `angular_leaf_spot` | **41** | 3 | 0 |
| `bean_rust` | 3 | **41** | 1 |
| `healthy` | 0 | 1 | **43** |

Wynik na final test, wyłącznie dla finalnego systemu i dopiero po utworzeniu tagu `final-freeze`:

| System | Metryka główna | Metryki pomocnicze |
|---|---|---|
| [nazwa z `final_system.md`] | | |

## Finalny system (Zadanie 5)

Pełny zapis jest w `final_system.md`. [Krótkie uzasadnienie wyboru na podstawie validation.]

## Reprodukcja

- **Środowisko:** Python 3.12, wirtualne środowisko `venv`.
- **Paczki:** `datasets`, `pillow`, `imagehash`, `pandas`, `numpy`, `scikit-learn`, `torch`, `torchvision`.
- **Generowanie podziałów i audyt (Zadanie 1):** `python audit_and_freeze.py` (tworzy `splits/` oraz `data/sample/`).
- **Uruchomienie baseline'ów (Zadanie 2):** `python baseline.py` (zapisuje metryki, predykcje i macierze pomyłek w `results/validation/`).
- **Sprzęt:** Desktop PC, CPU AMD Ryzen 7 5700X, 32 GB RAM, Windows 11.
- **Czas wykonania:** audyt ~2 min; Zadanie 2 ~83 s; Zadanie 3 (CPU, 15.6 MB peak RAM w Pythonie) ~35.2 s.
- **Podejście pretrained (Zadanie 3):** `python pretrained.py` (zapisuje metryki, predykcje i macierz pomyłek w `results/validation/`).

## Ograniczenia

1. **Brak metadanych o roślinach (`plant_id`):** Ryzyko obecności liści z tego samego krzaka po obu stronach podziału. Wnioskowanie dotyczy generalizacji na poziomie obrazu, a nie w pełni niezależnych biologicznie upraw.
2. **Rozmiar zbioru testowego:** 128 próbek oznacza zmianę wyniku o ok. 0.78 p.p. przy pojedynczym błędzie.
3. **Specyfika upraw:** Zdjęcia zebrano w Ugandzie, co może ograniczać transferowalność modelu na inne odmiany fasoli i warunki klimatyczne.

## Dziennik zmian

| Data | Zadanie | Co zmieniono i dlaczego |
|---|---|---|
| 2026-11-08 | Zadanie 1 | Inicjalizacja dokumentacji, audyt danych i zamrożenie podziałów w `splits/`. |
| 2026-11-29 | Zadanie 1 (poprawka) | Uzupełniono audyt o bezpośrednią weryfikację braków i integralności surowych danych źródłowych oraz dodano przykładowe obrazy do `data/sample/`. |
| 2026-11-29 | Zadanie 2 | Dodano `baseline.py` (`DummyClassifier` oraz histogramy HSV + `LogisticRegression` w `Pipeline`), zapisano wyniki w `results/validation/`, uzupełniono `results/experiment_log.md` i `README.md`. |
| 2026-12-20 | Zadanie 3 | Dodano `pretrained.py` (zamrożony `MobileNetV3 Small` + `LogisticRegression`), zaktualizowano `requirements.txt` (w tym zależności z Zadania 2 i PyTorch), uzupełniono `results/experiment_log.md` i `README.md`. |


## Licencja projektu

Projekt na licencji MIT. Zbiór danych na licencji MIT (AIR Lab Makerere University).