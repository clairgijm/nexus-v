*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME5_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME5_REQ_060 SSS_TOME5_REQ_049 SSS_TOME5_REQ_121 SSS_TOME5_REQ_046
	Lancer le scénario nominal
	Provoquer le cas dégradé

Couper puis rétablir la liaison 2
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: SSS_TOME5_REQ_125 SSS_TOME5_REQ_017 SSS_TOME5_REQ_036 SSS_TOME5_REQ_021 SSS_TOME5_REQ_066 SSS_TOME5_REQ_019 SSS_TOME5_REQ_121
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 3
	Documentation	@requirements: SSS_TOME5_REQ_097 SSS_TOME5_REQ_105 SSS_TOME5_REQ_070 SSS_TOME5_REQ_112 SSS_TOME5_REQ_079
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 4
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME5_REQ_081 SSS_TOME5_REQ_079 SSS_TOME5_REQ_019 SSS_TOME5_REQ_049
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé
	Contrôler les journaux

Provoquer le cas dégradé 5
	Documentation	@requirements: SSS_TOME5_REQ_027 SSS_TOME5_REQ_039 SSS_TOME5_REQ_066
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
