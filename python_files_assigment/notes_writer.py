licznik = 1
with open("my_notes.txt", "w") as plik:
	while True:
		linia = input("line %d ('done' to finish): " % licznik)
		if linia == "done":
			break
		if linia == "":
			continue
		plik.write("%d. %s\n" % (licznik, linia))
		licznik += 1
print("saved %d lines to my_notes.txt" % licznik)
