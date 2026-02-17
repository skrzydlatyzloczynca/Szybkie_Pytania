from django.contrib import admin
from .models import Quiz, Zadanie, SesjaQuizu, Odpowiedz


class ZadanieInline(admin.TabularInline):
    model = Zadanie
    extra = 1
    fields = ['numer_wariantu', 'tresc_latex', 'odpowiedz_a', 'odpowiedz_b', 
              'odpowiedz_c', 'odpowiedz_d', 'poprawna']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['nazwa', 'utworzony_przez', 'utworzony']
    inlines = [ZadanieInline]


@admin.register(SesjaQuizu)
class SesjaQuizuAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'kod_sesji', 'data_rozpoczecia', 'zakonczona']
    list_filter = ['zakonczona']


@admin.register(Odpowiedz)
class OdpowiedzAdmin(admin.ModelAdmin):
    list_display = ['sesja', 'zadanie', 'wybrana_odpowiedz', 'czas_odpowiedzi_sekund', 'czy_poprawna']
    list_filter = ['sesja']