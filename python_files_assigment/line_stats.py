nazwa = input("file name: ")
print("file name: ", nazwa)
najdluzsza = 0
znaki = 0
slowa = 0
licznik = 1
with open(nazwa, "r") as plik:
	for i in plik:
		print("%3d. %s" % (licznik, i))
		licznik += 1
		slowa = slowa + len(i.split())
		znaki = znaki + len(i.rstrip("\n"))
		if najdluzsza < len(i.rstrip("\n")):
			najdluzsza = len(i.rstrip("\n"))
	print("lines: ", licznik - 1)
	print("słowa: ", slowa)
	print("characters: ", znaki)
	print("longest line: ", najdluzsza)
