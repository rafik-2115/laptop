produkt1 = input("podaj pierwszy produkt: ")
produkt2 = input("podaj drugi produkt: ")
produkt3 = input("podaj trzeci produkt: ")
lista = []
lista.append(produkt1)
lista.append(produkt2)
lista.append(produkt3)
print("twoja lista: ", lista)
usun = input("jaki produkt chcesz usunac? ")
while True:
	if usun in lista:
		lista.remove(usun)
		print("produkt został usunięty")
		break
	else:
		print("podaj właściwy produkt")
		usun = input("jaki produkt chcesz usunąć? ")
print("finalna lista: ", lista)
