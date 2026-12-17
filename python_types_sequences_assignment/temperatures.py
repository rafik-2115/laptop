days = ("poniedzialek", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
temperatures = (18, 21, 19, 24, 22, 17, 20)
for i in (range(len(days))):
	print("%s: %s°C" % (days[i], temperatures[i]))
suma = 0
for temp in temperatures:
	suma = suma + temp
print("average temperature: %.2f" % (suma / len(temperatures)))
najwyzsza = temperatures[0]
indeks = 0
for i in range(len(temperatures)):
	if temperatures[i] > najwyzsza:
		najwyzsza = temperatures[i]
		indeks = i
print("najwyższa: %s°C on %s" % (najwyzsza , days[indeks]))
indeks = 0
najnizsza = temperatures[0]
for n in range(len(temperatures)):
	if temperatures[n] < najnizsza:
		najnizsza = temperatures[n]
		indeks = n
print("najnizsza: %s°C on %s" % (najnizsza, days[indeks]))
licznik = 0
for temp in temperatures:
	if temp > suma / len(temperatures):
		licznik = licznik + 1
print("dni powyzej sredniej: %s" % licznik)
