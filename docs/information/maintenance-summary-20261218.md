---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "maintenance-summary-20261218",
  "kind": "information",
  "version": 1,
  "title": "Podsumowanie prac utrzymaniowych 17–18 grudnia 2026",
  "status": "proposed",
  "owner": "autogrammar/nlp2cmd",
  "scope": "repository",
  "created": "2026-12-18",
  "updated": "2026-12-18",
  "review_after": "2027-01-18",
  "source_revision": "1ec50eb31a3d37bbb299a163a29d4fc085d82cc3",
  "affected_repositories": [
    "autogrammar/nlp2cmd"
  ],
  "evidence": [
    "https://github.com/autogrammar/nlp2cmd/pull/84",
    "https://github.com/autogrammar/nlp2cmd/pull/85",
    "https://github.com/autogrammar/nlp2cmd/pull/87",
    "https://github.com/autogrammar/nlp2cmd/pull/88",
    "https://github.com/autogrammar/nlp2cmd/pull/96"
  ]
}
---

# Informacja: Podsumowanie prac utrzymaniowych 17–18 grudnia 2026

<!-- docs:section purpose -->
## Cel

Dokument pokazuje, co zostało zrobione w nlp2cmd i w powiązanych
repozytoriach, co zostało do dokończenia i które sprawy wymagają decyzji
właściciela.

<!-- docs:section scope -->
## Zakres

Głównym tematem jest `autogrammar/nlp2cmd`. Inne repozytoria są wymienione
tylko tam, gdzie w tej samej serii prac coś w nich scalono albo coś je
blokuje. Stan sprawdzono 18 grudnia 2026.

<!-- docs:section evidence -->
## Dowody

- Scalone zmiany: PR wymienione w tabelach poniżej.
- Testy: pełny zestaw nlp2cmd na gałęzi ticket-054 dał 2865 zaliczonych
  i 1 pominięty; 413 testów jest wyłączonych w domyślnej konfiguracji.
- Złożoność: `radon cc`, liczona przed zmianą i po niej.
- Wersja pakietu: PyPI podaje nlp2cmd 1.1.28 z 18 października 2026.

<!-- docs:section content -->
## Treść

### Wykonane w nlp2cmd

| PR | Planfile | Wynik |
| --- | --- | --- |
| #50 | PLF-122 | Naprawione niezdefiniowane nazwy w 11 modułach. |
| #64 | PLF-136 | Naprawione importy `urllib` zepsute przy podziale mixinów przeglądarki. |
| #65 | PLF-29711 | `__pycache__` w `scripts/` jest ignorowany przez Git. |
| #83 | PLF-138 | Przywrócone wzorce powłoki przesłonięte przez zduplikowane klucze. |
| #84 | PLF-131 | `print_diagnosis`: złożoność z 36 na 2, wynik bez zmian. |
| #85 | PLF-130 | `detect_form_fields`: złożoność z 37 na 1, wynik bez zmian. |
| #87 | PLF-139 | Pola formularza nie są już zwracane podwójnie. |
| #88 | PLF-129 | `BrowserAdapter.generate`: złożoność z 40 na 8, plany bez zmian. |
| #96 | – | Przyjęty standard `wellmanifest/docs` i naprawione 15 linków w README. |

### Wykonane w innych repozytoriach

| Repozytorium | PR | Wynik |
| --- | --- | --- |
| doql | #28, #29 | Brakujące importy obsługi zapytań i błąd nazwy `slug` w generatorze Vite. |
| curllm | #39, #40 | Przyjęty new-project 0.20.176; naprawione niezdefiniowane nazwy w 13 modułach. |
| testql | #50 | Generator scenariuszy WebSocket nie kończy się już `NameError`. |
| codot, cql, eql | #40, #16, #9 | `__pycache__` w `scripts/` jest ignorowany przez Git. |

Naprawiono też synchronizację Planfile z GitHubem w nlp2cmd, curllm i gitev.

### Nowe tickety z tej rundy

| Planfile | GitHub | Priorytet | Problem |
| --- | --- | --- | --- |
| PLF-140 | #89 | wysoki | Nazwa pliku w cudzysłowie jest pomijana i dane nie są zapisywane. |
| PLF-141 | #90 | wysoki | „wpisz w pole: abc, naciśnij enter” wpisuje na stronie także słowa „naciśnij enter”. Angielskie `type:` nie działa wcale. |
| PLF-142 | #91 | normalny | „znajdź formularz” także wypełnia formularz, a „find form” tylko go szuka. |
| PLF-143 | #92 | niski | Przestarzały układ ustawień ruff w `pyproject.toml`. |
| PLF-144 | #93 | normalny | `fill_form` (27) i `get_credentials` (17) nadal przekraczają limit złożoności 15. |
| PLF-145 | #94 | normalny | Osiem funkcji o złożoności powyżej 50 bez własnego ticketu. |
| PLF-146 | #95 | wysoki | Przygotowanie wydania 1.1.29. |

<!-- docs:section limitations -->
## Ograniczenia

- Refaktoryzacje sprawdzono testami i porównaniem wyników, bez uruchamiania
  prawdziwej przeglądarki. Test PLF-130 i PLF-139 używa atrapy strony.
- PR #65, #83, #84 i #85 scalił ręcznie właściciel. PR #50, #64, #87, #88
  i #96 scalił niezależny Validator.
- Liczby dotyczące innych repozytoriów pochodzą z lokalnych checkoutów.

<!-- docs:section next_actions -->
## Dalsze kroki

### Do zrobienia bez decyzji właściciela

1. PLF-140 i PLF-141: oba błędy zmieniają to, co narzędzie robi na stronie
   lub z danymi.
2. PLF-132, PLF-133 i PLF-135: trzy najbardziej złożone funkcje (113, 168
   i 183). PLF-133 i PLF-135 wymagają podziału na kilka PR.
3. PLF-144, PLF-145, PLF-143 i PLF-134 (odświeżenie wyników VALLM).
4. PLF-113: szablon README ticketu pokazuje nieaktualny status po scaleniu.
   Poprawka należy do new-project.
5. Siedem starszych ticketów STARTER (002, 012, 016–020): przejrzeć,
   połączyć z PLF-132–135 i PLF-145 albo zamknąć.

### Decyzje właściciela

| Ticket | Decyzja |
| --- | --- |
| PLF-146 | Czy wydać 1.1.29. Użytkownicy PyPI nie mają poprawek scalonych po 18 października. |
| PLF-142 | Czy „znajdź formularz” ma tylko szukać, czy także wypełniać. |
| PLF-116 | Podniesienie chronionej zmiennej `NEW_PROJECT_RUNTIME_SHA`, potrzebne do przyjęcia new-project 0.20.176. |
| PLF-112 | Włączenie nlp2cmd do autonomicznej obsługi zgłoszeń. |
| PLF-108 | Zablokowany: własność plików governance w pakiecie wheel. |
| PLF-29710 | Nieśledzone szkielety ticketów w checkoutach głównych 18 repozytoriów. Blokują m.in. poprawki niezdefiniowanych nazw w redsl (35), nlp2uri (17), nlp2dsl (10) i iterun (10). |
| PLF-29712 | Niepublikowany commit synchronizacji standardów na lokalnym `main` w 10 repozytoriach: opublikować czy usunąć. W op3 jest osobny niepublikowany commit z poprawką. |
| VA-116 | Wpisy w rejestrze Validatora i jego aplikacja w testql. Bez nich PR w tych repozytoriach trzeba scalać ręcznie. |

PLF-29711 czeka na te same blokady w dbos, nlp2uri i redsl.
