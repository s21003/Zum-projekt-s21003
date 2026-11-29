# Dziennik eksperymentów

## Wpis: Trivial baseline (DummyClassifier)

- Data: 2026-11-29
- Zadanie: Zadanie 2
- Poziom (A, B albo C): A (punkt odniesienia)
- Cel albo hipoteza: Wyznaczenie dolnego progu skuteczności dla klasyfikatora bez dostępu do cech obrazu (predykcja najczęstszej klasy z `train`).
- Reprezentacja i preprocessing: Brak ekstrakcji cech (surowe etykiety zbioru `train`).
- Model i hiperparametry: `DummyClassifier(strategy="most_frequent", random_state=42)`.
- Co jest zamrożone, a co trenowane: Wyznaczana jest wyłącznie modalna klasa ze zbioru `train` (`bean_rust`).
- Sposób wyboru hiperparametrów (na validation albo walidacją krzyżową w obrębie train): Brak hiperparametrów do strojenia.
- Seed: 42
- Wynik na validation (metryka główna i pomocnicze): `macro-F1 = 0.1685`; `accuracy = 0.3383`, F1 per klasa: `angular_leaf_spot = 0.0000`, `bean_rust = 0.5056`, `healthy = 0.0000`.
- Koszt (czas, sprzęt, pamięć): 0.0061 s; CPU AMD Ryzen 7 5700X, 32 GB RAM, Windows 11.
- Pliki z wynikami w `results/`: `results/validation/metrics_trivial_baseline.json`, `results/validation/preds_trivial_baseline.csv`, `results/validation/cm_trivial_baseline.csv`.
- Commit: tag `task-2`
- Wnioski: Klasyfikator większościowy osiąga `macro-F1 = 0.1685` i całkowicie pomija dwie pozostałe klasy, co potwierdza zasadność użycia `macro-F1` jako metryki głównej.

## Wpis: Baseline Poziom A (Histogramy HSV + Regresja logistyczna)

- Data: 2026-11-29
- Zadanie: Zadanie 2
- Poziom (A, B albo C): A
- Cel albo hipoteza: Weryfikacja, czy globalny rozkład barw w przestrzeni HSV (16 przedziałów H, 8 S, 8 V) pozwala liniowemu klasyfikatorowi skutecznie odróżniać zdrowe zielone liście od zmian chorobowych (`angular_leaf_spot`, `bean_rust`).
- Reprezentacja i preprocessing: Konwersja RGB -> HSV, znormalizowane L1 histogramy 1D dla kanałów H (16 bins), S (8 bins) i V (8 bins) – łącznie 32 cechy na obraz; standaryzacja `StandardScaler()` dopasowana wyłącznie na `train` wewnątrz `sklearn.pipeline.Pipeline`.
- Model i hiperparametry: `LogisticRegression(C=0.1, max_iter=1000, random_state=42)`.
- Co jest zamrożone, a co trenowane: Ekstraktor histogramów HSV jest bezstanowy; `StandardScaler` oraz wagi regresji logistycznej są trenowane wyłącznie na `train` (1034 próbek).
- Sposób wyboru hiperparametrów (na validation albo walidacją krzyżową w obrębie train): 5-krotna stratyfikowana walidacja krzyżowa (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`) w obrębie `train` dla siatki `C in [0.01, 0.1, 1.0, 10.0]` (`cv_train_macro_f1 = 0.7092` dla `C=0.1`).
- Seed: 42
- Wynik na validation (metryka główna i pomocnicze): `macro-F1 = 0.7428`; `accuracy = 0.7444`, F1 per klasa: `angular_leaf_spot = 0.6588`, `bean_rust = 0.7473`, `healthy = 0.8222`.
- Koszt (czas, sprzęt, pamięć): 83.31 s (obejmuje ekstrakcję cech HSV i 5-fold CV dla 4 wartości C); CPU AMD Ryzen 7 5700X, 32 GB RAM, Windows 11.
- Pliki z wynikami w `results/`: `results/validation/metrics_baseline_hsv_logreg.json`, `results/validation/preds_baseline_hsv_logreg.csv`, `results/validation/cm_baseline_hsv_logreg.csv`.
- Commit: tag `task-2`
- Wnioski: Prosty model oparty na histogramach HSV poprawia wynik `macro-F1` o +0.5743 względem trivial baseline. Globalny rozkład kolorów dobrze wykrywa zdrowe liście (`F1 = 0.8222`), jednak gubi informację przestrzenną o kształcie zmian (kanciaste plamy vs drobne krosty rdzy), co skutkuje niższym F1 dla `angular_leaf_spot` (`0.6588`).