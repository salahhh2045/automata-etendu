# Présentation orale — Automates étendus

Prévoir environ 35 à 45 minutes, selon le temps consacré aux manipulations. Ouvrir le notebook dans le noyau du projet, agrandir la police et masquer les notifications. Pour une présentation au terminal, ouvrir le fichier examples/presentation.py dans l’éditeur et lancer le module.

**Ouverture (1 minute).** « Je pars d’un automate du TD3 pour répondre à trois questions. Quels mots accepte-t-il ? Comment simplifier sa représentation sans changer le langage ? Comment retrouver ce langage sous forme de grammaire ou d’expression ? » Montrer le schéma de la page 1 du manuel.

## 01. Lire un mot dans l’automate du TD3 · environ 2 min

Je pars de la figure du TD3. Je prédis le résultat avant d’exécuter : aa arrive dans l’état 2 ; ba reste dans le puits. Le langage est donc a suivi de zéro ou plusieurs a. Le mot vide reste dans l’état 1.

**À l’écran.** Exécuter la cellule 01. Deux chemins : [1, 2, 2] et [1, 3, 3]. Seul le premier se termine dans l’état final.

## 02. Explorer le graphe · environ 2 min

Je peux atteindre le puits depuis le départ. En partant du puits, je ne peux plus en sortir. Ici DFS et BFS ont le même ordre, mais ils choisissent leur prochain état différemment.

**À l’écran.** Exécuter la cellule 02. Les trois parcours affichent [1, 2, 3] sur cet exemple. Depuis 3, le seul état atteignable est 3.

## 03. Retirer les états inutiles · environ 2 min

Je retire 3. Les transitions sur b peuvent maintenant manquer : le rejet reste le même. Je montre les deux ensembles d’états pour vérifier que le premier automate a été conservé.

**À l’écran.** Exécuter la cellule 03. Les deux listes valent [1, 2]. Le nouvel automate perd son puits et reconnaît toujours le même langage.

## 04. Relier cycles et finitude · environ 2 min

Je distingue la boucle sur 3 et celle sur 2. Seule celle sur 2 permet d’allonger un mot accepté. Le langage vide est un exemple de langage fini.

**À l’écran.** Exécuter la cellule 04. Trois composantes unitaires. La boucle a de l’état 2 explique pourquoi le langage est infini.

## 05. Compléter et complémenter · environ 2 min

Sur le graphe émondé, une lecture de b s’arrête. Dans le complément elle doit accepter. Je complète d’abord pour donner un sens à toutes les lectures.

**À l’écran.** Exécuter la cellule 05. False puis True. Le complément accepte ba et le mot vide ; son union avec le langage initial est universelle.

## 06. Comparer deux langages · environ 2 min

Le graphe émondé a deux états, celui de départ en a trois. Pourtant aucun mot ne les distingue. Je montre les deux réponses pour expliquer cette différence.

**À l’écran.** Exécuter la cellule 06. True puis False. L’équivalence porte sur les mots. L’isomorphisme exige une bijection de tous les états, y compris les inaccessibles.

## 07. Préfixes, classes et minimisation · environ 2 min

Je teste le suffixe vide pour séparer 1 et 2, puis a pour séparer 1 et 3. Après lecture de b, plus aucun suffixe ne peut mener à l’acceptation : c’est le résiduel vide.

**À l’écran.** Exécuter la cellule 07. Classes [1], [2], [3]. Le préfixe vide de a est refusé. Les trois futurs sont respectivement a+, a* et le langage vide.

## 08. Passer d’un ε-NFA à un DFA · environ 2 min

Avant le premier caractère, deux états sont déjà actifs. Je suis ensuite le mot abb, puis je lis le mot à l’envers dans le miroir. La comparaison finale porte sur tous les mots.

**À l’écran.** Exécuter la cellule 08. La fermeture initiale vaut ['q0', 'q1']. abb est accepté ; son miroir bba est accepté par l’automate renversé.

## 09. Composer et quotienter · environ 2 min

Je coupe abb de deux manières : après a ou avant le dernier b. À gauche et à droite, les mots témoins diffèrent bien que le mot complet soit le même.

**À l’écran.** Exécuter la cellule 09. True et True : a + bb et ab + b appartiennent au langage. bb + b en est exclu.

## 10. Construire une expression régulière · environ 2 min

Je lis a comme un préfixe déjà consommé. Sa dérivée décrit exactement ce qu’on peut encore lire. Je compare ce raisonnement symbolique à l’acceptation de abb par les deux automates construits.

**À l’écran.** Exécuter la cellule 10. True et True. Après a, il reste b* à reconnaître. Thompson construit un ε-NFA ; les dérivées fournissent directement un DFA.

## 11. Éliminer un état et obtenir une regex · environ 2 min

Je supprime un état intermédiaire et reconstruis ses chemins avec des étiquettes. Pour vérifier l’expression affichée, je la reconvertis puis je teste un mot accepté et un refusé.

**À l’écran.** Exécuter la cellule 11. L’expression imprimée reconnaît ab*. Son écriture peut varier avec l’ordre d’élimination.

## 12. Résoudre les équations d’Arden · environ 2 min

J’écris les trois inconnues à côté du code. Le puits n’a pas de terme constant. J’élimine d’abord ce puits, puis je résous la boucle sur l’état final. La bibliothèque traite ici les systèmes issus d’un automate.

**À l’écran.** Exécuter la cellule 12. True. Pour le TD3, X3 est vide, X2 = aX2 ∪ ε donne a*, puis X1 = aX2 donne aa*.

## 13. Lire un arbre de dérivation · environ 2 min

Je relis les feuilles de gauche à droite. Elles reconstruisent le mot demandé. Un mot refusé ne produit aucun arbre, ce qui explique None.

**À l’écran.** Exécuter la cellule 13. aa et None. La dérivation est S ⇒ aS ⇒ aaS ⇒ aa. La conversion aller-retour conserve aussi le mot vide.

## 14. Exporter le graphe · environ 2 min

Je montre le SVG agrandi. La flèche entrante indique l’état initial ; le double cercle indique l’état final. Le fichier DOT permet de reprendre le graphe, et le PDF de l’insérer dans un compte rendu.

**À l’écran.** Exécuter la cellule 14. Quatre fichiers : td3.dot, td3.pdf, td3.svg et td3.tex. Ouvrir le SVG et repérer la double bordure de l’état 2.

## 15. Calculer un morphisme et un monoïde · environ 2 min

Un seul a et deux a consécutifs agissent de la même façon sur tous les états. Un b envoie tout dans le puits. Voilà pourquoi une infinité de mots se résume à trois transformations.

**À l’écran.** Exécuter la cellule 15. 3 et True. Les transformations sont l’identité, l’action de a et l’envoi de tous les états vers le puits par b.

## 16. Comprendre l’héritage · environ 2 min

J’ouvre le module de base pour montrer comment la composition évite de réécrire les mêmes parcours pour plusieurs types d’automates. Les diagrammes et la grammaire peuvent être obtenus depuis le même objet.

**À l’écran.** Exécuter la cellule 16. ExtendedDFA. Les méthodes des mixins se testent sur un automate concret construit avec des transitions valides.

**Conclusion (1 minute).** « J’ai vérifié le même langage par ses mots, ses états et ses représentations. Le manuel permet de rejouer les expériences séparément et la suite pytest couvre les cas limites. » Montrer la sortie réelle des tests de cette révision.
