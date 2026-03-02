from django.urls import path
from . import views

urlpatterns = [
    # Widoki dla nauczyciela
    path('', views.lista_quizow, name='lista_quizow'),
    path('historia/', views.historia_sesji, name='historia_sesji'),  # <-- DODAJ
    path('upload/', views.upload_xml, name='upload_xml'), 
    path('podglad/<int:quiz_id>/', views.podglad_quizu, name='podglad_quizu'),  # <-- DODAJ
    path('usun/<int:quiz_id>/', views.usun_quiz, name='usun_quiz'),
    path('uruchom/<int:quiz_id>/', views.uruchom_sesje, name='uruchom_sesje'),
    path('sesja/<int:sesja_id>/', views.panel_sesji, name='panel_sesji'),
    path('sesja/<int:sesja_id>/csv/', views.eksport_csv, name='eksport_csv'),  # <-- DODAJ TĘ LINIĘ
   
    # Widoki dla studenta
    path('q/<str:kod_sesji>/', views.quiz_student, name='quiz_student'),
    path('oczekiwanie/<int:odpowiedz_id>/', views.oczekiwanie, name='oczekiwanie'),
]