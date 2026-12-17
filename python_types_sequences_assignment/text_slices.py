zdanie = input("napisz jakies słowo: ")
if len(zdanie) < 10:
	print("komunikat")
	exit()
else:
	print("pierwsze piec liter: %s " % zdanie[:5])
	print("ostatnie piec liter: %s" % zdanie[-5:])
print("co drugi wyraz: %s" % zdanie[::2])
print("odwrócone: %s " % zdanie[::-1])
print("bez pierwszej i ostatniej litery: %s" % zdanie[1:-1])
dlugosc = len(zdanie)
if dlugosc % 2 ==0:
	srodek = zdanie[dlugosc // 2 - 1 : dlugosc // 2 + 1]
else:
	srodek = zdanie[dlugosc // 2]
print("srodek zdania: %s" % srodek)

