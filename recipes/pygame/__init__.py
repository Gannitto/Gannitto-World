from pythonforandroid.recipes.pygame import PygameRecipe as BasePygameRecipe


class PygameRecipe(BasePygameRecipe):
	version = '2.6.1'
	url = "".join([
		"https://",
		"github.com/",
		"pygame/pygame/archive/refs/tags/{version}.tar.gz",
	])
	patches = []


recipe = PygameRecipe()

