days = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
cyfra = int(input("wybierz liczba od 1 do 7: "))
if cyfra >= 1 and cyfra <= 7:
	print("dzień tygodnia: %s " % days[cyfra - 1])
else:
	print("error")
