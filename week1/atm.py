saldo = 1000
while True:
	print("=====atm=====\n 1. sprawdź saldo\n 2. wpłać kase\n 3.wypłać kase\n 4. wyjdź\n")
	wybor = int(input("wybierz opcje: "))
	if wybor == 1:
		print(f"twoje saldo: {saldo}\n")
	elif wybor == 2:
		dodaj = int(input("ile wpłacić?: "))
		if dodaj > 0:
			saldo = saldo + dodaj
		else:
			print("podaj odpowiednią kwote")
		print("aktualne saldo: ", saldo)
	elif wybor == 3:
		wyplac = int(input("ile chcesz wypłacić?: "))
		if wyplac > 0 and wyplac <= saldo:
			saldo = saldo - wyplac
		elif wyplac > saldo:
			print("kwota wyplaty nie może być wieksza od salda")
		else:
			print("podaj odpowiednią kwote")
		print("aktualne saldo", saldo)
	elif wybor == 4:
		break
	else:
		print("wybierz poprawną opcje")
