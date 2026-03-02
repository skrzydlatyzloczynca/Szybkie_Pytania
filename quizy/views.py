from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Quiz, Zadanie, SesjaQuizu, Odpowiedz
import random
import qrcode
from io import BytesIO
import base64


# ===== WIDOKI DLA NAUCZYCIELA =====

@login_required
def lista_quizow(request):
    """Lista quizów należących do zalogowanego nauczyciela"""
    quizy = Quiz.objects.filter(utworzony_przez=request.user).order_by('-utworzony')
    return render(request, 'quizy/lista_quizow.html', {'quizy': quizy})

@login_required
def usun_quiz(request, quiz_id):
    """Usunięcie quizu przez nauczyciela"""
    quiz = get_object_or_404(Quiz, id=quiz_id, utworzony_przez=request.user)
    
    if request.method == 'POST':
        nazwa = quiz.nazwa
        quiz.delete()
        # Można dodać komunikat sukcesu (wymaga messages framework)
        return redirect('lista_quizow')
    
    # Jeśli GET - pokaż potwierdzenie
    return render(request, 'quizy/usun_quiz.html', {'quiz': quiz})


@login_required
def uruchom_sesje(request, quiz_id):
    """Uruchomienie nowej sesji quizu"""
    quiz = get_object_or_404(Quiz, id=quiz_id, utworzony_przez=request.user)
    
    # Sprawdź czy quiz ma zadania
    if not quiz.zadania.exists():
        return HttpResponse("Ten quiz nie ma żadnych zadań!", status=400)
    
    if request.method == 'POST':
        limit_czasu = int(request.POST.get('limit_czasu', 60))
        
        # Utwórz nową sesję
        sesja = SesjaQuizu.objects.create(
            quiz=quiz,
            kod_sesji=SesjaQuizu.generuj_kod(),
            limit_czasu_sekund=limit_czasu
        )
        
        return redirect('panel_sesji', sesja_id=sesja.id)
    
    # return render(request, 'quizy/uruchom_sesje.html', {'quiz': quiz})
    return render(request, 'quizy/uruchom_sesje.html', {
        'quiz': quiz,
        'domyslny_limit': quiz.limit_czasu_domyslny
    })



@login_required
def panel_sesji(request, sesja_id):
    """Panel kontrolny sesji dla nauczyciela"""
    sesja = get_object_or_404(SesjaQuizu, id=sesja_id)
    
    # Sprawdź uprawnienia
    if sesja.quiz.utworzony_przez != request.user:
        return HttpResponse("Brak uprawnień", status=403)
    
    # Obsługa zakończenia quizu
    if request.method == 'POST' and 'zakoncz' in request.POST:
        sesja.zakonczona = True
        sesja.save()
    
    # Generuj QR code
    url = request.build_absolute_uri(f'/q/{sesja.kod_sesji}/')
    qr = qrcode.make(url, box_size=10)
    buffer = BytesIO()
    qr.save(buffer, format='PNG')
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    

# Statystyki
    odpowiedzi = sesja.odpowiedzi.all()
    liczba_odpowiedzi = odpowiedzi.count()
    
    if liczba_odpowiedzi > 0:
        liczba_poprawnych = sum(1 for odp in odpowiedzi if odp.czy_poprawna())
        procent_poprawnych = round((liczba_poprawnych / liczba_odpowiedzi) * 100, 1)
    else:
        liczba_poprawnych = 0
        procent_poprawnych = 0
    
    context = {
        'sesja': sesja,
        'qr_code': f"data:image/png;base64,{qr_base64}",
        'url': url,
        'liczba_odpowiedzi': liczba_odpowiedzi,
        'liczba_poprawnych': liczba_poprawnych,
        'procent_poprawnych': procent_poprawnych,
    }

    return render(request, 'quizy/panel_sesji.html', context)


@login_required
def historia_sesji(request):
    """Lista wszystkich sesji nauczyciela"""
    # Pobierz sesje quizów należących do nauczyciela
    sesje = SesjaQuizu.objects.filter(
        quiz__utworzony_przez=request.user
    ).select_related('quiz').order_by('-data_rozpoczecia')
    
    # Oblicz statystyki dla każdej sesji
    sesje_ze_statystykami = []
    for sesja in sesje:
        odpowiedzi = sesja.odpowiedzi.all()
        liczba_odpowiedzi = odpowiedzi.count()
        liczba_poprawnych = sum(1 for odp in odpowiedzi if odp.czy_poprawna()) if liczba_odpowiedzi > 0 else 0
        
        sesje_ze_statystykami.append({
            'sesja': sesja,
            'liczba_odpowiedzi': liczba_odpowiedzi,
            'liczba_poprawnych': liczba_poprawnych,
        })
    
    return render(request, 'quizy/historia_sesji.html', {
        'sesje_ze_statystykami': sesje_ze_statystykami
    })


# ===== WIDOKI DLA STUDENTA =====
'''
def quiz_student(request, kod_sesji):
    """Widok quizu dla studenta"""
    sesja = get_object_or_404(SesjaQuizu, kod_sesji=kod_sesji)
    
    if sesja.zakonczona:
        return render(request, 'quizy/sesja_zakonczona.html')
    
    # Losuj zadanie z dostępnych wariantów
    zadania = list(sesja.quiz.zadania.all())
    if not zadania:
        return HttpResponse("Quiz nie ma zadań", status=400)
    
    zadanie = random.choice(zadania)
    
    if request.method == 'POST':
        wybrana = request.POST.get('odpowiedz')
        czas_sekund = int(request.POST.get('czas_sekund', 0))
        
        # Zapisz odpowiedź
        odpowiedz = Odpowiedz.objects.create(
            sesja=sesja,
            zadanie=zadanie,
            wybrana_odpowiedz=wybrana,
            czas_odpowiedzi_sekund=czas_sekund
        )
        
        return redirect('oczekiwanie', odpowiedz_id=odpowiedz.id)
    
    context = {
        'zadanie': zadanie,
        'limit_czasu': sesja.limit_czasu_sekund,
        'kod_sesji': kod_sesji
    }
    return render(request, 'quizy/quiz_student.html', context)
'''
def quiz_student(request, kod_sesji):
    """Widok quizu dla studenta"""
    sesja = get_object_or_404(SesjaQuizu, kod_sesji=kod_sesji)
    
    if sesja.zakonczona:
        return render(request, 'quizy/sesja_zakonczona.html')
    
    if request.method == 'POST':
        # Pobierz zadanie które student WIDZIAŁ
        zadanie_id = request.POST.get('zadanie_id')
        zadanie = get_object_or_404(Zadanie, id=zadanie_id)
        
        wybrana = request.POST.get('odpowiedz')
        czas_sekund = int(request.POST.get('czas_sekund', 0))
        
        # Zapisz odpowiedź
        odpowiedz = Odpowiedz.objects.create(
            sesja=sesja,
            zadanie=zadanie,
            wybrana_odpowiedz=wybrana,
            czas_odpowiedzi_sekund=czas_sekund
        )
        
        return redirect('oczekiwanie', odpowiedz_id=odpowiedz.id)
    
    # GET - losuj zadanie
    zadania = list(sesja.quiz.zadania.all())
    if not zadania:
        return HttpResponse("Quiz nie ma zadań", status=400)
    
    zadanie = random.choice(zadania)
    
    context = {
        'zadanie': zadanie,
        'limit_czasu': sesja.limit_czasu_sekund,
        'kod_sesji': kod_sesji
    }
    return render(request, 'quizy/quiz_student.html', context)


def oczekiwanie(request, odpowiedz_id):
    """Strona oczekiwania na zakończenie quizu i feedback"""
    odpowiedz = get_object_or_404(Odpowiedz, id=odpowiedz_id)
    sesja = odpowiedz.sesja
    
    czy_dobrze = odpowiedz.czy_poprawna()
    
    context = {
        'sesja': sesja,
        'czy_dobrze': czy_dobrze,
        'poprawna': odpowiedz.zadanie.poprawna,
        'wybrana': odpowiedz.wybrana_odpowiedz,
        'zadanie': odpowiedz.zadanie
    }
    return render(request, 'quizy/oczekiwanie.html', context)

@login_required
def podglad_quizu(request, quiz_id):
    """Podgląd wszystkich wariantów quizu"""
    quiz = get_object_or_404(Quiz, id=quiz_id, utworzony_przez=request.user)
    zadania = quiz.zadania.all().order_by('numer_wariantu')
    
    return render(request, 'quizy/podglad_quizu.html', {
        'quiz': quiz,
        'zadania': zadania
    })


@login_required
def upload_xml(request):
    """Upload quizu z pliku XML"""
    if request.method == 'POST':
        if 'xml_file' not in request.FILES:
            return render(request, 'quizy/upload_xml.html', {
                'error': 'Nie wybrano pliku'
            })
        
        xml_file = request.FILES['xml_file']
        
        # Walidacja rozszerzenia
        if not xml_file.name.endswith('.xml'):
            return render(request, 'quizy/upload_xml.html', {
                'error': 'Plik musi mieć rozszerzenie .xml'
            })
        
        # Parsuj XML
        from .xml_parser import QuizXMLParser
        
        parser = QuizXMLParser(xml_file, request.user)
        quiz = parser.parse()
        
        if quiz:
            return redirect('lista_quizow')
        else:
            return render(request, 'quizy/upload_xml.html', {
                'error': 'Błąd parsowania XML',
                'details': parser.errors
            })
    
    return render(request, 'quizy/upload_xml.html')







import csv
from django.http import HttpResponse

@login_required
def eksport_csv(request, sesja_id):
    """Eksport wyników sesji do pliku CSV"""
    sesja = get_object_or_404(SesjaQuizu, id=sesja_id)
    
    # Sprawdź uprawnienia
    if sesja.quiz.utworzony_przez != request.user:
        return HttpResponse('Brak uprawnień', status=403)
    
    # Przygotuj odpowiedź HTTP jako plik CSV
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="quiz_{sesja.kod_sesji}_{sesja.data_rozpoczecia.strftime("%Y%m%d_%H%M")}.csv"'
    
    # Dodaj BOM dla prawidłowego wyświetlania polskich znaków w Excelu
    response.write('\ufeff')
    
    writer = csv.writer(response)
    
    # Nagłówek CSV
    writer.writerow(['Treść pytania', 'Poprawna odpowiedź', 'Udzielona odpowiedź', 'Czas (sekundy)', 'Wynik'])
    
    # Dane - każda odpowiedź w osobnym wierszu
    for odp in sesja.odpowiedzi.select_related('zadanie').order_by('timestamp'):
        # Usuń znaki $ z LaTeX dla czytelności (opcjonalnie)
        tresc = odp.zadanie.tresc_latex.replace('$', '')
        
        wynik = 'Poprawna' if odp.czy_poprawna() else 'Błędna'
        
        writer.writerow([
            tresc,
            odp.zadanie.poprawna,
            odp.wybrana_odpowiedz,
            odp.czas_odpowiedzi_sekund,
            wynik
        ])
    
    return response