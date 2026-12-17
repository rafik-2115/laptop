task 1.1
1. aby otworzyc plik nalezy uzyc plik = open("dane.txt", "w"), w to tryb zapisu, plik to zmienna, a dane.txt to nazwa pliku
2. aby napisac pojedynczy tekst to po uzyciu open piszemy w nowej linijce plik.write("tekst")
3. aby przejsc do nowej lini to robimy \n
4. aby dopisac tekst to robimy plik = open("dane.txt", "a"), bo a dopisuje tekst 
5. "w" usuwa poprzednia zawartosc pliku i zapisuje nowa
6. na koniec piszemy plik.close() aby zamknac plik i zeby sie zapisal
7. tryb "x" sprawdza czy plik juz istnieje wiec jesli nie chcemy nadpisac pliku najlepiej uzyc "x" aby sprwadzic czy nie mamy juz takiego pliku
8. with open("dane.txt", "w") as plik: (od nowej linijki) plik.write("tekst"). jesli uzywasz with open() to nie musisz uzywac plik.close()
9. with open("dane.txt", "w", encoding="utf-8") as plik: ... pozwala na korzystanie z polskich znakow
taks 2.1
1. with open("plik.txt", "r") as plik:
	print(plik.read())
2. with open("plik.txt", "r") as plik:
	print(plik.readline())
3. with open("plik.txt", "r") as plik:
	print(plik.readlines())
4. with open("plik.txt", "r") as plik:
	for i in plik:
		print(i)
5. with open("plik.txt", "r") as plik:
	linia = plik.readlines()
	print(linia[0][-1])
indeks 0 swiadczy o pierwszej linii a -1 o ostatnim znaku
6. nic
7. nie ma takiego pliku
8. .strip() usuwa spacje na poczatku i koncu oraz znacznik \n
9. for i in plik:
	print(i)
10. jesli chce tylko odczytac to moge napisac open bez "r"
task 3.1
1. metoda .write("teskt") zwraca liczbe zapisanych znakow
2. write zapisuje dokladnie podany tekst a print dodaje na koniec linijki automatycznie \n
3. .writelines(zmienna) zapisuje tekst ktory jest zapisany w zmiennej
4. produkt = "%s %d %.2f" % ("mleko", 2, 4.50)
5. tekst do 12 liter to %12s, liczba o szerokosci 8, dwa miejsca po przecinku to %8.2f, liczba calkowita o szerokosci 4 to %4d
6. write() chce stringu dlatego 42 nie dziala bo to int a str(42) dziala bo to string
7. wyrownanie tekstu do prawej to %10s a do lewej %-10s
