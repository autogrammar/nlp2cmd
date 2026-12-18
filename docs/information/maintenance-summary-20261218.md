---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "maintenance-summary-20261218",
  "kind": "information",
  "version": 3,
  "title": "Podsumowanie prac utrzymaniowych 17–18 grudnia 2026",
  "status": "proposed",
  "owner": "autogrammar/nlp2cmd",
  "scope": "repository",
  "created": "2026-12-18",
  "updated": "2026-12-18",
  "review_after": "2027-01-18",
  "source_revision": "a3a37667a004f7cf707ed09051f61f91aaf73bd0",
  "affected_repositories": [
    "autogrammar/nlp2cmd"
  ],
  "evidence": [
    "https://github.com/autogrammar/nlp2cmd/blob/901c59b174bcd9d4274c708e938e2b5d432e9831/docs/information/maintenance-summary-20261218.md",
    "https://github.com/autogrammar/nlp2cmd/pull/117",
    "https://github.com/autogrammar/nlp2cmd/pull/129",
    "https://github.com/autogrammar/nlp2cmd/pull/131",
    "https://github.com/autogrammar/nlp2cmd/pull/132",
    "https://github.com/autogrammar/nlp2cmd/pull/133",
    "https://github.com/autogrammar/nlp2cmd/blob/e22ada6/docs/information/maintenance-summary-20261218.md",
    "https://github.com/autogrammar/nlp2cmd/pull/139",
    "https://github.com/autogrammar/nlp2cmd/pull/141",
    "https://pypi.org/pypi/nlp2cmd/1.1.29/json",
    "https://github.com/autogrammar/nlp2cmd/actions/runs/50307290200",
    "https://github.com/autogrammar/nlp2cmd/issues/95"
  ]
}
---

# Informacja: Podsumowanie prac utrzymaniowych 17–18 grudnia 2026

<!-- docs:section purpose -->
## Cel

**Wersja 1.1.29 jest na PyPI od 18 grudnia 2026, 14:58 UTC.** Opublikowane
pliki mają te same skróty co pliki sprawdzone po #141. Użytkownik może
wyszukać formularz bez jego wypełnienia. Polecenie pobrania firm i zapisu
do JSON działa także po instalacji pakietu.

W archiwum źródłowym jeden z 522 testów nie przechodzi, bo brakuje pliku
porównawczego. Zainstalowany program działa poprawnie.

<!-- docs:section scope -->
## Zakres

Stan na 18 grudnia 2026 po scaleniu [#135](https://github.com/autogrammar/nlp2cmd/pull/135) o 13:46 UTC.
Od [pierwszej wersji raportu](https://github.com/autogrammar/nlp2cmd/blob/901c59b174bcd9d4274c708e938e2b5d432e9831/docs/information/maintenance-summary-20261218.md) scalono 24 PR z gałęzią `main`.
Poniższe wyniki dotyczą [545f21a](https://github.com/autogrammar/nlp2cmd/commit/545f21a8d0cce2b69082753b67d8378f88e29622) z poprawką archiwum źródłowego
z ticketu 078. Pierwsza wersja obejmuje wcześniejsze PR #50, #64, #65,
#83–85, #87, #88 i #96 oraz stan innych repozytoriów.

Trzecia wersja dodaje sekcję „Wydanie 1.1.29”. Dotyczy ona rewizji
[a3a3766](https://github.com/autogrammar/nlp2cmd/commit/a3a37667a004f7cf707ed09051f61f91aaf73bd0) po scaleniu [#141](https://github.com/autogrammar/nlp2cmd/pull/141), z której powstało wydanie.

<!-- docs:section evidence -->
## Dowody

| Próba | Wynik |
| --- | --- |
| [CI dla #135](https://github.com/autogrammar/nlp2cmd/actions/runs/50307290200) | Na Pythonie 3.11 i 3.12 po 3308 testów zakończonych powodzeniem, 7 pominiętych i 413 poza zestawem CI. |
| Wybrane testy lokalne | 489 zaliczonych w repozytorium. Na Pythonie 3.11.13 i 3.12.7 po 432 z bezpośrednio zbudowanego pakietu oraz po 432 z archiwum. To te same przypadki. |
| [Kontrola instalacji](../../scripts/check_installed_wheel.py) | W obu środowiskach można załadować pięć poleceń i odczytać ich wersję. W 1.1.28 dało się załadować trzy. Poprawkę dwóch punktów wejścia zawiera [#34](https://github.com/autogrammar/nlp2cmd/pull/34). |
| [Porównanie schematu i planów](../../tools/sync_form_schema.py) | Te same wyniki dla 23 047 poleceń w repozytorium i po instalacji na obu interpreterach. |
| [Cytaty, nazwy plików i wyszukiwanie](../../tests/unit/test_browser_literal_matrix.py) | W 5688 planach wysyłka występuje dokładnie w 2700 przypadkach, w których jej zażądano. Przed #129 treść 1188 argumentów różniła się od oczekiwanej. Po zmianie wszystkie są zgodne. |
| Pobieranie i zapis | W ośmiu próbach z atrapą strony obie metody zapisu utworzyły poprawne tablice JSON z dwoma rekordami, także w ścieżkach ze spacjami i z `~/`. |

### Wydanie 1.1.29

| Próba | Wynik |
| --- | --- |
| Skróty plików z [PyPI](https://pypi.org/pypi/nlp2cmd/1.1.29/json) | Wheel i archiwum źródłowe są identyczne z plikami zbudowanymi z a3a3766. |
| Testy z archiwum, Python 3.11.13 i 3.12.7 | Na każdym 514 zaliczonych, 7 pominiętych i 1 niezaliczony. |
| Te same testy po dodaniu `data/patterns.json` i Playwrighta | 522 zaliczone w każdej z czterech instalacji. Wheel się nie zmienił. |
| Polecenia bez wymaganej wartości, np. `delete file` | Pięć z pięciu zwraca pusty wynik i nazwę brakującego argumentu. |
| Porównanie 23 047 planów | Ten sam wynik z kodu źródłowego, z wheel i z archiwum. |

| Przedmiot | SHA-256 |
| --- | --- |
| Wheel 1.1.29 z PyPI | `fd050127bfec83531b6d9326106cc3fa1cbe760f4199012e9a2521d64f484406` |
| Archiwum źródłowe 1.1.29 z PyPI | `249dc05529101f017bebcc88033f26240e646e2167aaea1498c9523837fe1895` |

Niezaliczony test to `test_package_has_every_keyword_of_the_repository` z [#139](https://github.com/autogrammar/nlp2cmd/pull/139).
Porównuje pakiet z `data/patterns.json`, a archiwum nie zawiera tego pliku.

### Stan po #135

[PyPI](https://pypi.org/pypi/nlp2cmd/json) o 13:44 UTC wskazywało 1.1.28
z 18 października. W tym pakiecie 22 794 z 23 047 sekwencji kroków
różniły się od obecnych oczekiwań, w tym 5760 dodawało wysyłkę
bez polecenia. W kandydacie oba wyniki wynoszą zero. Zestaw celowo zawiera
mylące adresy, nazwy i cytaty. Proporcje nie opisują ruchu użytkowników.

Obie drogi budowania 1.1.29 dały identyczny plik wheel z 558 wpisami.
Sprawdzono wykaz `RECORD` i zgodność z kodem. Skróty SHA-256 pozwalają
odróżnić kolejne kompilacje o tym samym numerze wersji.

| Przedmiot | SHA-256 |
| --- | --- |
| Wheel 1.1.28 z PyPI | `a2b1603c6c762dc36c03a92c1c698a5ee70af051420653b67d0f1db489cd17ab` |
| Wheel 1.1.29 po #135 | `801769926ccafdca81cb16908de8857e30a3ec6a6af4d8985a3c59256c75d1ac` |
| Wynik `tools/sync_form_schema.py --fingerprint` dla 23 047 planów, pole `outcomes` | `d3ee7301115d83e9b672620d45053fba333aea730f060c2e82de4be9f294c4ce` |

<!-- docs:section content -->
## Treść

### Zmiany po [#97](https://github.com/autogrammar/nlp2cmd/pull/97)

| Zgłoszenie | Scalone PR | Zmiana |
| --- | --- | --- |
| [PLF-132](https://github.com/autogrammar/nlp2cmd/issues/77) | [#116](https://github.com/autogrammar/nlp2cmd/pull/116) | Podzielono starszą funkcję pobierania danych o firmach na mniejsze części. |
| [PLF-133](https://github.com/autogrammar/nlp2cmd/issues/78) | [#124](https://github.com/autogrammar/nlp2cmd/pull/124) | Wszystkie plany akcji korzystają z jednego modułowego silnika. |
| [PLF-135](https://github.com/autogrammar/nlp2cmd/issues/80) | [#126](https://github.com/autogrammar/nlp2cmd/pull/126) | Podzielono obsługę trybu uruchamiania w CLI. Sprawdzają ją testy zachowania. |
| [PLF-140](https://github.com/autogrammar/nlp2cmd/issues/89) | [#100](https://github.com/autogrammar/nlp2cmd/pull/100) | Zapis zachowuje nazwę pliku w cudzysłowie oraz po „zapisz jako”. |
| [PLF-141](https://github.com/autogrammar/nlp2cmd/issues/90) | [#101](https://github.com/autogrammar/nlp2cmd/pull/101) | Polecenie wciśnięcia Enter nie trafia do wpisywanego tekstu. Działa składnia `type:`. |
| [PLF-142](https://github.com/autogrammar/nlp2cmd/issues/91) | [#107](https://github.com/autogrammar/nlp2cmd/pull/107), [#119](https://github.com/autogrammar/nlp2cmd/pull/119), [#129](https://github.com/autogrammar/nlp2cmd/pull/129) | „Znajdź formularz” i `find form` tylko wyszukują. Adresy, ścieżki i cytowane dane nie dodają akcji. Jawne polecenie wysyłki po cytacie nadal działa. |
| [PLF-144](https://github.com/autogrammar/nlp2cmd/issues/93) | [#130](https://github.com/autogrammar/nlp2cmd/pull/130) | Uproszczono wypełnianie formularzy i wyszukiwanie danych logowania. |
| [PLF-146](https://github.com/autogrammar/nlp2cmd/issues/95) | [#114](https://github.com/autogrammar/nlp2cmd/pull/114), [#122](https://github.com/autogrammar/nlp2cmd/pull/122), [#128](https://github.com/autogrammar/nlp2cmd/pull/128), [#131](https://github.com/autogrammar/nlp2cmd/pull/131), [#132](https://github.com/autogrammar/nlp2cmd/pull/132) | Uzgodniono wersje biblioteki i przykładów, uzupełniono opis zmian, kontrolę instalacji i 27 testów cytatów w CI. |
| [PLF-147](https://github.com/autogrammar/nlp2cmd/issues/98) | [#103](https://github.com/autogrammar/nlp2cmd/pull/103) | Nazwa pliku przed adresem nie zmienia celu nawigacji. |
| [PLF-148](https://github.com/autogrammar/nlp2cmd/issues/99) | [#106](https://github.com/autogrammar/nlp2cmd/pull/106) | Zapis do `.json` tworzy tablicę rekordów. Klucze i polskie znaki pozostają w danych. |
| [PLF-149](https://github.com/autogrammar/nlp2cmd/issues/102) | [#104](https://github.com/autogrammar/nlp2cmd/pull/104) | Obie ścieżki zapisu tworzą potrzebne katalogi, obsługują `~/` i zachowują nazwę pliku. |
| [PLF-150](https://github.com/autogrammar/nlp2cmd/issues/105) | [#108](https://github.com/autogrammar/nlp2cmd/pull/108) | Komunikaty diagnostyczne są widoczne dopiero w trybie debugowania. |
| [PLF-151](https://github.com/autogrammar/nlp2cmd/issues/109) | [#117](https://github.com/autogrammar/nlp2cmd/pull/117) | Pakiet zawiera te same reguły pobierania i zapisu co repozytorium. Test wykrywa różnicę między kopiami `form_schema.json`. |
| [PLF-152](https://github.com/autogrammar/nlp2cmd/issues/110) | [#113](https://github.com/autogrammar/nlp2cmd/pull/113) | Pamięć podręczna generowania korzysta z zadeklarowanego klienta HTTP. Brak `requests` nie wyłącza już tej ścieżki. |
| [PLF-155](https://github.com/autogrammar/nlp2cmd/issues/115) | [#118](https://github.com/autogrammar/nlp2cmd/pull/118) | Filtr firm sprawdza nazwę hosta. Tekst `x.com` w dłuższej nazwie lub ścieżce nie wyklucza strony. |
| [PLF-156](https://github.com/autogrammar/nlp2cmd/issues/120) | [#121](https://github.com/autogrammar/nlp2cmd/pull/121) | Silnik wykonujący plany przywraca przełączanie kart i filtrowanie kroków. |
| [PLF-158](https://github.com/autogrammar/nlp2cmd/issues/125) | [#135](https://github.com/autogrammar/nlp2cmd/pull/135) | Nazwy plików i zasobów trafiają do generowanych poleceń. Dodano testy poleceń wieloznacznych. |
| [PLF-159](https://github.com/autogrammar/nlp2cmd/issues/127) | [#133](https://github.com/autogrammar/nlp2cmd/pull/133) | Dane logowania są dopasowywane do hosta strony. Podobny fragment adresu nie wystarcza. |

### Zmiany po [#135](https://github.com/autogrammar/nlp2cmd/pull/135)

| Zgłoszenie | Scalone PR | Zmiana | W 1.1.29 |
| --- | --- | --- | --- |
| [PLF-159](https://github.com/autogrammar/nlp2cmd/issues/127) | [#136](https://github.com/autogrammar/nlp2cmd/pull/136) | Przed wpisaniem zapisanego hasła program sprawdza otwartą stronę. | Tak |
| [PLF-158](https://github.com/autogrammar/nlp2cmd/issues/125) | [#138](https://github.com/autogrammar/nlp2cmd/pull/138) | Polecenie bez wymaganej wartości jest odrzucane. | Tak |
| [PLF-154](https://github.com/autogrammar/nlp2cmd/issues/112) | [#139](https://github.com/autogrammar/nlp2cmd/pull/139) | Pakiet zawiera brakujące wzorce poleceń. | Tak |
| [PLF-157](https://github.com/autogrammar/nlp2cmd/issues/123) | [#140](https://github.com/autogrammar/nlp2cmd/pull/140) | Krok zastąpiony krokami zapasowymi ma poprawny status. | Tak |
| [PLF-146](https://github.com/autogrammar/nlp2cmd/issues/95) | [#137](https://github.com/autogrammar/nlp2cmd/pull/137), [#141](https://github.com/autogrammar/nlp2cmd/pull/141) | Uzupełniono archiwum źródłowe i opis zmian. | Tak |
| [PLF-153](https://github.com/autogrammar/nlp2cmd/issues/111) | [#142](https://github.com/autogrammar/nlp2cmd/pull/142), [#145](https://github.com/autogrammar/nlp2cmd/pull/145) | Program i dokumentacja nie używają już modułu, który czytał dane ze stałej ścieżki na jednym komputerze. | Nie |

### Dlaczego testy pakietu były potrzebne

W repozytorium i w instalacji działały różne kopie schematu. Przed #117
polecenie „pobierz firmy z katalog.pl i zapisz jako "firmy.json"” mogło
zakończyć się na otwarciu strony. Teraz plan zawiera pobranie firm i zapis.
Sama zgodność wersji też nie wystarczała. Test z #131 odrzucił wcześniejszy
wheel 1.1.29 z #128, w którym słowo `submit` wewnątrz cytatu dodawało akcję.

W archiwum źródłowym brakowało `data/form_schema.json` oraz
`examples/04_domain_specific/__init__.py`. Na bazie #129 siedem
z 341 testów nie przeszło na każdym interpreterze. Po dołączeniu obu
plików przeszło 341 z 341. Zmieniło się tylko archiwum źródłowe.
Plik wheel pozostał identyczny. Tę zmianę obejmuje ticket 078.

<!-- docs:section limitations -->
## Ograniczenia

- Archiwum 1.1.29 na PyPI pozostanie bez `data/patterns.json`, bo opublikowanego pliku nie można podmienić. Dołączenie go w kolejnej wersji odrzucono, ponieważ ten plik ma zostać usunięty z repozytorium.
- Testy sprawdzały plany i sztuczne rekordy. Nie wysyłano formularzy ani nie używano prawdziwych danych logowania.
- Właściciel scalił #133. [Pierwsza](https://github.com/autogrammar/nlp2cmd/pull/133#pullrequestreview-6411218690) i [druga](https://github.com/autogrammar/nlp2cmd/pull/133#pullrequestreview-6411266759) recenzja wskazują w treści `8b1c8f7`. Po włączeniu #132 końcowy commit `a142d1f` przeszedł CI. Brakuje potwierdzenia recenzji dla tego identyfikatora.
- PLF-108 pozostaje zablokowany. [Manifest](../../.governance/manifest.json) przypisuje `pyproject.toml` do governance i integracji. Budowanie działa, a kontrola zakresu dopuściła zmianę archiwum w ramach integracji. Sprawa własności pozostaje osobną decyzją.
- Welllint 0.3.1 zgłasza `PKG-WELLMAN`. Projekt nie deklaruje zależności Wellman w `pyproject.toml`. Lokalny Wellman 0.20.38 zgłasza też `GOV-DOCS-DRIFT` dla przyjętego standardu dokumentacji. Należy uzgodnić wersję narzędzia z konfiguracją CI.

<!-- docs:section next_actions -->
## Dalsze kroki

1. Usunąć `data/patterns.json` i `data/templates.json` razem z testem, który porównuje je z pakietem. Katalog `data/` ma od [#144](https://github.com/autogrammar/nlp2cmd/pull/144) właściciela, więc można to zrobić zwykłym ticketem. Przed następnym wydaniem uruchomić testy z samego archiwum.
2. Dokończyć usuwanie modułu z [PLF-153](https://github.com/autogrammar/nlp2cmd/issues/111) ([#143](https://github.com/autogrammar/nlp2cmd/pull/143)) i poprawić rozpoznawanie czasowników ([PLF-160](https://github.com/autogrammar/nlp2cmd/issues/134)).
3. Pozostają [PLF-143](https://github.com/autogrammar/nlp2cmd/issues/92) (Ruff), [PLF-145](https://github.com/autogrammar/nlp2cmd/issues/94) (złożoność), [PLF-134](https://github.com/autogrammar/nlp2cmd/issues/79) (VALLM) i [PLF-113](https://github.com/autogrammar/nlp2cmd/issues/72) (status w szablonie ticketu).
4. [PLF-116](https://github.com/autogrammar/nlp2cmd/issues/73), [PLF-112](https://github.com/autogrammar/nlp2cmd/issues/71) oraz VA-116 wymagają odrębnych decyzji o chronionej konfiguracji i rejestracji. Nie zmieniano tych ustawień.
5. PLF-29710 i PLF-29712 dotyczą odpowiednio szkieletów ticketów w 18 repozytoriach i lokalnych commitów w 10 według wersji pierwszej. Przed porządkowaniem sprawdzić właściciela, kopię i historię każdej gałęzi. Zachować zmiany do osobnego przeglądu.
