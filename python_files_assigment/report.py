products = ("cofee", "tea", "cocoa")
prices = (12.5, 8.0, 15.25)
quantities = (3, 2, 4)
suma = 0
with open ("report_print.txt", "w") as plik:
	print("Product Report", file=plik)
	print("%-12s %8s %4s %8s" % ("name", "price", "quantity", "value"), file=plik)
	for i in range(3):
		print("%-12s %8.2f %4d %8.2f" % (products[i], prices[i], quantities[i], prices[i] * quantities[i]), file=plik)
		suma = suma + (prices[i] * quantities[i])
	print("suma:", suma,  file=plik)

