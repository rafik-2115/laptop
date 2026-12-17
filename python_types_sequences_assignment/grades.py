grades = [45, 72, 88, 51, 90, 63]
suma = 0
for oceny in grades:
	suma = suma + oceny
print("totaL: ", suma)
print("average: %.2f" % (suma / 6))
zaliczone = 0
for oceny in grades:
	if oceny >= 50:
		zaliczone = zaliczone + 1
print("passing grades: ", zaliczone)
najwyzsza = grades[0]
for oceny in grades:
	if oceny > najwyzsza:
		najwyzsza = oceny
print(najwyzsza)
najmniejsza = grades[0]
for oceny in grades:
	if oceny < najmniejsza:
		najmniejsza = oceny
print(najmniejsza)
