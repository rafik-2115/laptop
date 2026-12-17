produkty = []
ceny = []
ilosci = []

with open("inventory.txt", "w") as plik:
	plik.write("inventory report\n")
	plik.write("==============================\n")
	plik.write("%-12s" % "product")
	plik.write("%-6s" % "price")
	plik.write("%8s" % "quantity")
	plik.write("%8s" % "value\n")

	while True:
                produkt = input("product ('done' to finish): ")

                if produkt == "done":
                        break
                elif produkt == "":
                        continue

                while True:
                        try:
                                cena = float(input("price: "))
                                if cena > 0:
                                        break
                                print("Cena musi być większa od zera")
                        except ValueError:
                                print("Podaj poprawną liczbę")

                while True:
                        try:
                                ilosc = int(input("quantity: "))
                                if ilosc > 0:
                                        break
                                print("Ilość musi być większa od zera")
                        except ValueError:
                                print("Podaj poprawną liczbę")

                produkty.append(produkt)
                ceny.append(cena)
                ilosci.append(ilosc)
	suma = 0
	for i in range(len(produkty)):
		suma = suma + (ceny[i] * ilosci[i])
		plik.write("%-12s" % produkty[i] + "%6.2f" % ceny[i] + "%8d" % ilosci[i] + "%8.2f" % (ceny[i] * ilosci[i]) + "\n")
	plik.write("==============================\n")
	plik.write("total: %.2f\n" % suma)
with open ("inventory.txt", "r") as plik:
	print(plik.read())


