import math
import time
from itertools import permutations
def lire_test(nom_fichier):
    fichier = open(nom_fichier, "r", encoding="utf-8")
    lignes = []
    for ligne in fichier:
        ligne = ligne.strip()
        if ligne != "":
            lignes.append(ligne)
    fichier.close()
    premiere_ligne = lignes[1].replace(",", " ").split()
    nbr_sites = int(premiere_ligne[0])
    nbr_vehicules = int(premiere_ligne[1])
    vehicules = []
    sites = []
    for ligne in lignes:
        valeurs = ligne.replace(",", " ").split()
        if valeurs[0].startswith("V_"):
            vehicule = {
                "nom": valeurs[0],
                "capacite": int(valeurs[1]),
                "x": float(valeurs[2]),
                "y": float(valeurs[3]),
                "seuil": float(valeurs[4])
            }
            vehicules.append(vehicule)
        elif valeurs[0] == "b" or valeurs[0].startswith("s_"):
            site = {
                "nom": valeurs[0],
                "quantite": int(valeurs[1]),
                "x": float(valeurs[2]),
                "y": float(valeurs[3])
            }
            sites.append(site)
    if len(vehicules) != nbr_vehicules:
        raise ValueError("Nombre de vehicules incorrect.")
    if len(sites) != nbr_sites + 1:
        raise ValueError("Nombre de sites incorrect.")
    if sites[0]["nom"] != "b":
        raise ValueError("Le premier site doit etre le depot b.")
    print("Lecture terminee avec succes.")
    return nbr_sites, nbr_vehicules, vehicules, sites
def distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
def meilleure_tournee(vehicule, groupe, depot):
    if len(groupe) == 0:
        d = distance(
            vehicule["x"], vehicule["y"],
            depot["x"], depot["y"]
        )
        if d <= vehicule["seuil"]:
         return d, ()
        else:
         return None, None
    meilleure_distance = None
    meilleur_ordre = None
    for ordre in permutations(groupe):
        x = vehicule["x"]
        y = vehicule["y"]
        total = 0
        for site in ordre:
            d = distance(
                x, y,
                site["x"], site["y"]
            )
            total = total + d
            x = site["x"]
            y = site["y"]
        total = total + distance(
            x, y,
            depot["x"], depot["y"]
        )
        if total <= vehicule["seuil"]:
            if meilleure_distance == None or total < meilleure_distance:
               meilleure_distance = total
               meilleur_ordre = ordre
    return meilleure_distance, meilleur_ordre
def algorithme_exact(vehicules, sites):
    depot = sites[0]
    fermes = sites[1:]
    capacite_totale = sum(
        v["capacite"] for v in vehicules
    )
    quantite_totale = sum(
        s["quantite"] for s in fermes
    )
    if quantite_totale > capacite_totale:
        return None, None
    meilleur_total = None
    meilleure_solution = None
    groupes = []
    quantites = []
    for v in vehicules:
        groupes.append([])
        quantites.append(0)
    def affecter_site(i):
        nonlocal meilleur_total, meilleure_solution
        if i == len(fermes):
            distance_totale = 0
            solution = []
            for j in range(len(vehicules)):
                d, ordre = meilleure_tournee(
                    vehicules[j],
                    groupes[j],
                    depot
                )
                if ordre is None:
                    return
                distance_totale += d
                solution.append({
                    "vehicule": vehicules[j],
                    "ordre": ordre,
                    "distance": d,
                    "lait": quantites[j]
                })
            if meilleure_solution is None or distance_totale < meilleur_total:
                meilleur_total = distance_totale
                meilleure_solution = solution
            return
        site = fermes[i]
        for j in range(len(vehicules)):
            v = vehicules[j]
            nouveau_lait = quantites[j] + site["quantite"]
            if nouveau_lait <= v["capacite"]:
                groupes[j].append(site)
                quantites[j] = nouveau_lait
                affecter_site(i + 1)
                groupes[j].pop()
                quantites[j] -= site["quantite"]
    affecter_site(0)
    if meilleure_solution is None:
        return None, None
    return meilleur_total, meilleure_solution
def algorithme_glouton(vehicules, sites):
    depot = sites[0]
    fermes = sites[1:]
    non_visitees = fermes.copy()
    tournees = []
    for v in vehicules:
        tournees.append({
            "vehicule": v,
            "ordre": [],
            "x": v["x"],
            "y": v["y"],
            "lait": 0,
            "distance": 0
        })
    while len(non_visitees) > 0:
        meilleure_distance = None
        meilleur_vehicule = None
        meilleure_ferme = None
        for t in tournees:
            v = t["vehicule"]
            for s in non_visitees:
                d = distance(
                    t["x"], t["y"],
                    s["x"], s["y"]
                )
                nouveau_lait = t["lait"] + s["quantite"]
                distance_retour = distance(
                    s["x"], s["y"],
                    depot["x"], depot["y"]
                )
                nouvelle_distance = t["distance"] + d
                if (nouveau_lait <= v["capacite"]
                    and nouvelle_distance + distance_retour
                    <= v["seuil"]):
                    if meilleure_distance is None or d < meilleure_distance:
                        meilleure_distance = d
                        meilleur_vehicule = t
                        meilleure_ferme = s
        if meilleure_ferme is None:
            return None, None
        meilleur_vehicule["ordre"].append(meilleure_ferme)
        meilleur_vehicule["lait"] += meilleure_ferme["quantite"]
        meilleur_vehicule["distance"] += meilleure_distance
        meilleur_vehicule["x"] = meilleure_ferme["x"]
        meilleur_vehicule["y"] = meilleure_ferme["y"]
        non_visitees.remove(meilleure_ferme)
    distance_totale = 0
    for t in tournees:
        d = distance(
            t["x"], t["y"],
            depot["x"], depot["y"]
        )
        t["distance"] += d
        distance_totale += t["distance"]
        if t["distance"] > t["vehicule"]["seuil"]:
            return None, None
    return distance_totale, tournees
def evaluer_solution(solution, vehicules, sites):
    if solution is None:
        return False
    if len(solution) != len(vehicules):
        return False
    depot = sites[0]
    fermes = sites[1:]
    sites_visites = []
    vehicules_visites = []
    for t in solution:
        v = t["vehicule"]
        ordre = t["ordre"]
        if v["nom"] in vehicules_visites:
            return False
        vehicules_visites.append(v["nom"])
        lait = sum(
            s["quantite"] for s in ordre
        )
        if lait > v["capacite"]:
            return False
        x = v["x"]
        y = v["y"]
        distance_parcourue = 0
        for s in ordre:
            distance_parcourue += distance(
                x, y,
                s["x"], s["y"]
            )
            x = s["x"]
            y = s["y"]
            sites_visites.append(s["nom"])
        distance_parcourue += distance(
            x, y,
            depot["x"], depot["y"]
        )
        if distance_parcourue > v["seuil"]:
            return False
    noms_vehicules = [v["nom"] for v in vehicules]
    if sorted(vehicules_visites) != sorted(noms_vehicules):
        return False
    noms_fermes = [s["nom"] for s in fermes]
    if sorted(sites_visites) != sorted(noms_fermes):
        return False
    return True
def afficher_solution(solution):
    for t in solution:
        print("\nVehicule :", t["vehicule"]["nom"])
        print("Depart ->", end=" ")
        for site in t["ordre"]:
            print(site["nom"], "->", end=" ")
        print("b")
        lait = sum(
            s["quantite"] for s in t["ordre"]
        )
        print("Quantite de lait :", lait)
        print("Distance :", round(t["distance"], 2))
resultats = []
print("\n========== COMPARAISON DES 5 TESTS ==========")
for i in range(1, 6):
    nom_fichier = "test0" + str(i) + ".txt"
    print("\n========== TEST", i, "==========")
    nbr_sites, nbr_vehicules, vehicules, sites = lire_test(nom_fichier)
    debut = time.perf_counter()
    total_exact, solution_exact = algorithme_exact(
        vehicules, sites
    )
    fin = time.perf_counter()
    temps_exact = fin - debut
    if evaluer_solution(solution_exact, vehicules, sites):
        statut_exact = "OPTIMAL"
        distance_exacte = round(total_exact, 2)
    else:
        statut_exact = "INFAISABLE"
        distance_exacte = "-"
    debut = time.perf_counter()
    total_glouton, solution_glouton = algorithme_glouton(
        vehicules, sites
    )
    fin = time.perf_counter()
    temps_glouton = fin - debut
    if evaluer_solution(solution_glouton, vehicules, sites):
        statut_glouton = "FAISABLE"
        distance_gloutonne = round(total_glouton, 2)
    else:
        statut_glouton = "ECHEC"
        distance_gloutonne = "-"
    resultats.append({
        "test": "Test " + str(i),
        "algorithme": "Exact",
        "statut": statut_exact,
        "distance": distance_exacte,
        "temps": temps_exact
    })
    resultats.append({
        "test": "Test " + str(i),
        "algorithme": "Glouton",
        "statut": statut_glouton,
        "distance": distance_gloutonne,
        "temps": temps_glouton
    })
    print("\n--- Algorithme exact ---")
    print("Statut :", statut_exact)
    print("Distance totale :", distance_exacte)
    print("Temps :", round(temps_exact, 6), "secondes")
    if statut_exact == "OPTIMAL":
        afficher_solution(solution_exact)
    print("\n--- Algorithme glouton ---")
    print("Statut :", statut_glouton)
    print("Distance totale :", distance_gloutonne)
    print("Temps :", round(temps_glouton, 6), "secondes")
    if statut_glouton == "FAISABLE":
        afficher_solution(solution_glouton)
print("\n\n========== TABLEAU COMPARATIF FINAL ==========")
print("Test | Algorithme | Statut | Distance totale | Temps ")
for r in resultats:
    print(
        r["test"], "|",
        r["algorithme"], "|",
        r["statut"], "|",
        r["distance"], "|",
        r["temps"] )
print("\n========== FIN DU PROGRAMME ==========")
