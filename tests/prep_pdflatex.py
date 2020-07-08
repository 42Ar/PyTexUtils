from sys import argv

with open("latex_template.tex", "r") as template:
	res = template.read().replace("[name]", argv[1].strip().replace("_", "\\_"))
	with open(argv[1].strip(), "r") as tabular:
		res = res.replace("[tabular]", tabular.read())
		with open("latex_template_tmp.tex", "w") as out:
			out.write(res)
