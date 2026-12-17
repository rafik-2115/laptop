sekret = 7
proba = 0
liczba = int(input("podaj liczbe: "))
while  liczba != sekret:
	if liczba < sekret:
		print("za mało")
		proba = proba + 1
	else:
		print("za dużo")
		proba = proba + 1
	liczba = int(input("jeszcze raz: "))
print(f"zgadłeś za {proba} próbą")
