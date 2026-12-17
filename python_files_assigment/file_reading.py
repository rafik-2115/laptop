with open("my_notes.txt", "r") as plik:
	linia = plik.readlines()
	print(linia[0][-1])
