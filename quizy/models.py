from django.db import models
from django.contrib.auth.models import User
import random
import string


class Quiz(models.Model):
    nazwa = models.CharField(max_length=200, verbose_name="Nazwa (prywatna)")
    tytul = models.CharField(max_length=200, verbose_name="Tytuł (publiczny)", blank=True)
    limit_czasu_domyslny = models.IntegerField(default=120, verbose_name="Domyślny limit czasu (sekundy)")
    utworzony_przez = models.ForeignKey(User, on_delete=models.CASCADE)
    utworzony = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nazwa

    class Meta:
        verbose_name_plural = "Quizy"



class Zadanie(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='zadania')
    numer_wariantu = models.IntegerField()
    tresc_latex = models.TextField(verbose_name="Treść pytania")
    odpowiedz_a = models.TextField(verbose_name="Odpowiedź A")
    odpowiedz_b = models.TextField(verbose_name="Odpowiedź B")
    odpowiedz_c = models.TextField(verbose_name="Odpowiedź C")
    odpowiedz_d = models.TextField(verbose_name="Odpowiedź D")
    ODPOWIEDZI = [('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')]
    poprawna = models.CharField(max_length=1, choices=ODPOWIEDZI, verbose_name="Poprawna odpowiedź")

    def __str__(self):
        return f"{self.quiz.nazwa} - wariant {self.numer_wariantu}"

    class Meta:
        verbose_name_plural = "Zadania"


class SesjaQuizu(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='sesje')
    kod_sesji = models.CharField(max_length=20, unique=True, db_index=True)
    data_rozpoczecia = models.DateTimeField(auto_now_add=True)
    limit_czasu_sekund = models.IntegerField(default=60, verbose_name="Limit czasu (sekundy)")
    zakonczona = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.quiz.nazwa} - {self.kod_sesji}"

    class Meta:
        verbose_name_plural = "Sesje quizów"

    @staticmethod
    def generuj_kod():
        """Generuje unikalny 8-znakowy kod sesji"""
        while True:
            kod = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not SesjaQuizu.objects.filter(kod_sesji=kod).exists():
                return kod


class Odpowiedz(models.Model):
    sesja = models.ForeignKey(SesjaQuizu, on_delete=models.CASCADE, related_name='odpowiedzi')
    zadanie = models.ForeignKey(Zadanie, on_delete=models.CASCADE)
    wybrana_odpowiedz = models.CharField(max_length=1)
    czas_odpowiedzi_sekund = models.IntegerField(verbose_name="Czas odpowiedzi (sekundy)")
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sesja {self.sesja.kod_sesji} - odpowiedź"

    class Meta:
        verbose_name_plural = "Odpowiedzi"

    def czy_poprawna(self):
        return self.wybrana_odpowiedz == self.zadanie.poprawna