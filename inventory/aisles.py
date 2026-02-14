def aisle_for_item(name: str) -> str:
    n = name.strip().lower()
    produce = {"apple", "banana", "orange", "lettuce", "tomato"}
    dairy   = {"milk", "cheese", "yogurt", "eggs", "egg"}
    bakery  = {"bread", "bagel", "croissant"}
    meat    = {"chicken", "beef", "pork"}
    pantry  = {"rice", "pasta", "beans", "cereal"}
    if n in produce: return "produce"
    if n in dairy:   return "dairy"
    if n in bakery:  return "bakery"
    if n in meat:    return "meat"
    return "pantry"
