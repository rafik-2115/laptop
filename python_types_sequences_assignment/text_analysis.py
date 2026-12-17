zdanie = input("podaj zdanie: ")
print("znaki: %d" % len(zdanie))
slowa = zdanie.split()
print("słowa: ", len(slowa))
samogloska = 0
for litera in zdanie:
	if litera in "aeiouyąęóAEIOUYĄĘÓ":
		samogloska = samogloska + 1
print("samogłoski: ", samogloska)
print("pierwsze słowo: %s" % slowa[0])
print("ostatnie słowo: %s" % slowa[-1])
print("odwrócone: %s" % zdanie[::-1])
print("słowa w odwróconej kolejności: ",  " ".join(slowa[::-1]))
