# Projekt AiPO – Klasyfikacja obrazów na zbiorze POLLEN73S

## 1. Informacje o projekcie
Projekt realizowany w ramach przedmiotu AiPO.
**Temat:** Klasyfikacja ziaren pyłku na podstawie obrazów.
**Zbiór danych:** POLLEN73S
**Kategoria:** A – Klasyfikacja obrazów
**Liczba klas:** 73
**Liczba obrazów:** 2523

## 2. Cel projektu
Celem projektu jest opracowanie modelu uczenia
rozpoznającego klasy ziaren pyłku na podstawie obrazów.
Projekt wykorzystuje transfer learning oraz porównanie
dwóch strategii uczenia modelu.

## 3. Technologie
- Python
- PyTorch
- Torchvision
- Google Colab
- ONNX
- ONNX Runtime
- INT8 Quantization
- FastAPI
- Docker
- pytest

## 4. Pipeline projektu
1. Analiza eksploracyjna danych (EDA).
2. Podział danych na train, validation i test.
3. Baseline bez uczenia głębokiego.
4. Transfer learning – zamrożony backbone.
5. Fine-tuning modelu.
6. Eksport modelu do ONNX.
7. Test zgodności PyTorch i ONNX Runtime.
8. Kwantyzacja INT8.
9. Benchmark CPU.
10. API i Docker.
11. Testy i dokumentacja.

## 5. Model bazowy
ResNet18 – model pretrenowany na ImageNet.

## 6. Środowisko treningowe
Google Colab z wykorzystaniem GPU.

## 7. Struktura projektu
- data/ – dane i informacje o zbiorze
- models/ – wytrenowane modele
- src/ – kod źródłowy
- api/ – API
- tests/ – testy
- reports/ – raporty i wyniki

## 8. Uruchomienie
Instrukcja uruchomienia projektu zostanie uzupełniona
po przygotowaniu modelu ONNX, API i Dockera.

## 9. Autor
Imię i nazwisko: Arkadiusz Haznar

## 10. Deklaracja wykorzystania AI
Szczegóły wykorzystania narzędzi AI znajdują się w pliku AI_USAGE.md.
