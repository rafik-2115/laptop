suma = 0
pytanie = int(input("podaj liczbe (0 zatrzymuje): "))
while pytanie != 0:
	suma = suma + pytanie
	pytanie = int(input("podaj liczbe: "))
print("suma: ", suma)
