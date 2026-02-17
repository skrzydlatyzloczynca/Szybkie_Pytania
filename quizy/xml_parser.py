import xml.etree.ElementTree as ET
from .models import Quiz, Zadanie


class QuizXMLParser:
    """Parser plików XML z quizami"""
    
    def __init__(self, xml_content, user):
        """
        Args:
            xml_content: String z zawartością XML lub ścieżka do pliku
            user: Użytkownik tworzący quiz
        """
        self.xml_content = xml_content
        self.user = user
        self.errors = []
    
    def parse(self):
        """
        Parsuje XML i tworzy quiz w bazie danych.
        Returns:
            Quiz object lub None jeśli błąd
        """
        try:
            # Parsuj XML
            if isinstance(self.xml_content, str) and self.xml_content.startswith('<?xml'):
                root = ET.fromstring(self.xml_content)
            else:
                tree = ET.parse(self.xml_content)
                root = tree.getroot()
            
            # Pobierz metadane
            nazwa = root.find('nazwa')
            if nazwa is None or not nazwa.text:
                self.errors.append("Brak elementu <nazwa> w XML")
                return None
            
            tytul = root.find('tytul')
            tytul_text = tytul.text if tytul is not None and tytul.text else nazwa.text
            
            limit_czasu = root.find('limit_czasu')
            limit_czasu_val = int(limit_czasu.text) if limit_czasu is not None else 60
            
            # Utwórz quiz
            quiz = Quiz.objects.create(
                nazwa=nazwa.text.strip(),
                tytul=tytul_text.strip(),
                limit_czasu_domyslny=limit_czasu_val,
                utworzony_przez=self.user
            )
            
            # Parsuj zadania
            zadania = root.findall('zadanie')
            if not zadania:
                self.errors.append("Brak zadań w XML")
                quiz.delete()
                return None
            
            for zadanie_xml in zadania:
                self._parse_zadanie(quiz, zadanie_xml)
            
            # Sprawdź czy dodano jakieś zadania
            if quiz.zadania.count() == 0:
                self.errors.append("Nie udało się sparsować żadnego zadania")
                quiz.delete()
                return None
            
            return quiz
            
        except ET.ParseError as e:
            self.errors.append(f"Błąd parsowania XML: {e}")
            return None
        except Exception as e:
            self.errors.append(f"Nieoczekiwany błąd: {e}")
            return None
    
    def _parse_zadanie(self, quiz, zadanie_xml):
        """Parsuje pojedyncze zadanie"""
        try:
            # Numer wariantu
            wariant = zadanie_xml.get('wariant')
            if not wariant:
                self.errors.append("Zadanie bez atrybutu 'wariant'")
                return
            
            # Treść
            tresc = zadanie_xml.find('tresc')
            if tresc is None or not tresc.text:
                self.errors.append(f"Zadanie wariant {wariant}: brak treści")
                return
            
            # Odpowiedzi
            odpowiedzi_xml = zadanie_xml.find('odpowiedzi')
            if odpowiedzi_xml is None:
                self.errors.append(f"Zadanie wariant {wariant}: brak elementu <odpowiedzi>")
                return
            
            poprawna = odpowiedzi_xml.get('poprawna')
            if not poprawna or poprawna.upper() not in ['A', 'B', 'C', 'D']:
                self.errors.append(f"Zadanie wariant {wariant}: nieprawidłowa poprawna odpowiedź")
                return
            
            odp_a = odpowiedzi_xml.find('a')
            odp_b = odpowiedzi_xml.find('b')
            odp_c = odpowiedzi_xml.find('c')
            odp_d = odpowiedzi_xml.find('d')
            
            if None in [odp_a, odp_b, odp_c, odp_d]:
                self.errors.append(f"Zadanie wariant {wariant}: brak wszystkich odpowiedzi (a,b,c,d)")
                return
            
            # Utwórz zadanie
            Zadanie.objects.create(
                quiz=quiz,
                numer_wariantu=int(wariant),
                tresc_latex=tresc.text.strip(),
                odpowiedz_a=odp_a.text.strip() if odp_a.text else "",
                odpowiedz_b=odp_b.text.strip() if odp_b.text else "",
                odpowiedz_c=odp_c.text.strip() if odp_c.text else "",
                odpowiedz_d=odp_d.text.strip() if odp_d.text else "",
                poprawna=poprawna.upper()
            )
            
        except Exception as e:
            self.errors.append(f"Błąd parsowania zadania wariant {wariant}: {e}")