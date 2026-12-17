lista = []
while True:
	produkt = input("podaj produkt (albo 'done'): ")
	if produkt == "done":
		break
	elif produkt == "":
		continue
	elif produkt in lista:
		print("produkt juz jest na liscie")
	else:
		lista.append(produkt)
print("shopping list: ")
numer = 1
for produkt in lista:
	print("%d. %s" % (numer, produkt))
	numer = numer + 1
print("ilosc produtków: ", len(lista))
