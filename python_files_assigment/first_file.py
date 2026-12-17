line = "first line"
second = "second line"
with open("draft.txt", "w") as plik:
	plik.write("%s\n" % line)
with open("draft.txt", "r") as plik:
	print(plik.read())
with open("draft.txt", "a") as plik:
	plik.write("%s\n" % second)

with open("draft.txt", "w") as plik:
	plik.write("%s\n" % line)
with open("draft.txt", "w") as plik:
	for i in range(1,4):
		plik.write("%d.%s\n" % (i, line))
with open("draft.txt", "w") as plik:
	plik.write("Hello\n")
	plik.write("World\n")
