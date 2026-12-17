with open("draft.txt", "r") as plik:
	print("|" + plik.read() + "|")
with open("draft.txt", "r") as plik:
	print(len(plik.read()))
with open("draft.txt", "r") as plik:
	pierwsza = plik.readline()
	reszta = plik.readlines()
	print(pierwsza, reszta)
with open("draft.txt", "r") as plik:
	for i in plik:
		print(len(i))
with open("draft.txt", "r") as plik:
	print(plik.read())
	print(plik.read())
#with open("draft.txt", "r") as plik:
#	plik.write("dupa")
# pojawi sie blad ze nie mozesz pisac bo jest tryb "r"
#with open("missing.txt", "r") as plik:
#	print(plik)
# pojawi sie blad ze nie ma takiego pliku
