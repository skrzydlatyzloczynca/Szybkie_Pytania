# Szybkie Pytania (Quizy)

Aplikacja webowa (Django) do prowadzenia quizów na żywo w klasie/na wykładzie.

## Co robi aplikacja

- **Nauczyciel** loguje się na swoje konto, wgrywa pytania quizu w formacie XML (treść pytania, cztery odpowiedzi A-D, poprawna odpowiedź, opcjonalny limit czasu).
- Nauczyciel **uruchamia sesję** dla wybranego quizu — aplikacja generuje unikalny 8-znakowy kod sesji oraz kod QR prowadzący do adresu sesji.
- **Uczniowie** dołączają do sesji przez link `/q/<kod_sesji>/` (np. skanując QR) i odpowiadają na pytania w ustalonym limicie czasu.
- Nauczyciel widzi **panel sesji na żywo** i może ją zakończyć w dowolnym momencie.
- Po zakończeniu sesji dostępna jest **historia sesji** oraz **eksport wyników do CSV**.

### Stos technologiczny

- Python 3.13, Django 6.0
- PostgreSQL (produkcyjnie) / SQLite (lokalnie)
- Gunicorn + WhiteNoise (serwowanie plików statycznych na Heroku)
- `qrcode` (generowanie kodów QR), `python-decouple` + `dj-database-url` (konfiguracja przez zmienne środowiskowe)

## Format pliku XML z quizem

```xml
<?xml version="1.0" encoding="UTF-8"?>
<quiz>
    <nazwa>Nazwa quizu (widoczna tylko dla nauczyciela)</nazwa>
    <tytul>Tytuł quizu (widoczny dla uczniów)</tytul>
    <limit_czasu>60</limit_czasu>
    <zadanie wariant="1">
        <tresc>Treść pytania</tresc>
        <odpowiedzi poprawna="A">
            <a>Treść odpowiedzi A</a>
            <b>Treść odpowiedzi B</b>
            <c>Treść odpowiedzi C</c>
            <d>Treść odpowiedzi D</d>
        </odpowiedzi>
    </zadanie>
    <!-- kolejne elementy <zadanie> ... -->
</quiz>
```

## Uruchomienie lokalne

1. Sklonuj repozytorium i przejdź do jego katalogu.
2. Utwórz i aktywuj wirtualne środowisko:
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Linux/macOS
   ```
3. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```
4. Utwórz plik `.env` w katalogu głównym projektu (obok `manage.py`):
   ```
   DEBUG=True
   SECRET_KEY=dowolny-losowy-klucz
   DATABASE_URL=sqlite:///db.sqlite3
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```
5. Wykonaj migracje i utwórz konto administratora/nauczyciela:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
6. Uruchom serwer deweloperski:
   ```bash
   python manage.py runserver
   ```

## Instalacja / wdrożenie na Heroku

Wymagania: konto na [Heroku](https://www.heroku.com), zainstalowany [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli) oraz git.

1. **Zaloguj się do Heroku CLI:**
   ```bash
   heroku login
   ```

2. **Utwórz nową aplikację Heroku** (lub pomiń ten krok, jeśli aplikacja już istnieje — patrz sekcja niżej):
   ```bash
   heroku create nazwa-twojej-aplikacji
   ```

3. **Dodaj bazę danych PostgreSQL** (Heroku automatycznie ustawi zmienną `DATABASE_URL`):
   ```bash
   heroku addons:create heroku-postgresql:essential-0
   ```

4. **Ustaw wymagane zmienne środowiskowe:**
   ```bash
   heroku config:set SECRET_KEY="wygeneruj-dlugi-losowy-klucz"
   heroku config:set DEBUG=False
   heroku config:set ALLOWED_HOSTS="nazwa-twojej-aplikacji.herokuapp.com"
   ```
   Losowy `SECRET_KEY` możesz wygenerować np. poleceniem:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```

5. **Wypchnij kod na Heroku:**
   ```bash
   git push heroku main
   ```
   Heroku automatycznie rozpozna projekt Django dzięki plikom `requirements.txt`, `runtime.txt` i `Procfile` (`web: gunicorn quiz_project.wsgi`) i zbuduje aplikację.

6. **Wykonaj migracje bazy danych na Heroku:**
   ```bash
   heroku run python manage.py migrate
   ```

7. **Utwórz konto nauczyciela (superużytkownika):**
   ```bash
   heroku run python manage.py createsuperuser
   ```

8. **Otwórz aplikację w przeglądarce:**
   ```bash
   heroku open
   ```

### Aktualizacja już istniejącej aplikacji

Ten projekt jest już wdrożony na Heroku (aplikacja `szybkie-pytanie`, zdalne repo `heroku`). Aby wdrożyć nową wersję kodu, wystarczy:

```bash
git add .
git commit -m "opis zmian"
git push heroku main
```

Jeśli pojawiły się nowe migracje, po wdrożeniu uruchom dodatkowo:
```bash
heroku run python manage.py migrate
```

## Zmienne środowiskowe

| Zmienna         | Opis                                                              |
|-----------------|--------------------------------------------------------------------|
| `SECRET_KEY`    | Klucz Django używany m.in. do podpisywania sesji — musi być tajny |
| `DEBUG`         | `True` lokalnie, `False` na produkcji                             |
| `DATABASE_URL`  | Adres bazy danych (na Heroku ustawiany automatycznie przez dodatek `heroku-postgresql`) |
| `ALLOWED_HOSTS` | Lista dozwolonych domen, oddzielona przecinkami                   |
