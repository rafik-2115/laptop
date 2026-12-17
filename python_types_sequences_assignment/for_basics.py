owoce = ["jabko", "banan", "wisnia"]
liczby = [4, 7, 2, 9, 1]
slowo = "python"
for owoc in owoce:
	print("owoc: %s" % owoc)
for owoc in owoce:
	print(owoc, len(owoc))
suma = 0
for cyfra in liczby:
	suma = cyfra + suma
print(suma)
parzysta = 0
for cyfra in liczby:
	if cyfra % 2 == 0:
		parzysta = parzysta + 1
print("liczba parzystych: %d" % parzysta)
for litera in slowo:
	print(litera)
for liczba in range(5):
	print(liczba)
