cena = float(input("podaj cene: "))
ilosc = int(input("ile produktów: "))
total = cena * ilosc
rabat = total * 85 / 100
print(f"cena przed rabatem: {total}\n cena po rabacie: {rabat:.2f}")
