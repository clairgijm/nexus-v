*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME10_002
...	@requirements: SSS_TOME10_REQ_056, SSS_TOME10_REQ_013, SSS_TOME10_REQ_029, SSS_TOME10_REQ_102,
...	SSS_TOME10_REQ_037, SSS_TOME10_REQ_022, SSS_TOME10_REQ_078, SSS_TOME10_REQ_024,
...	SSS_TOME10_REQ_094, SSS_TOME10_REQ_039
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms

*** Test Cases ***
Provoquer le cas dégradé 1
	Rejouer la séquence opérateur	${DELAI}
	Lancer le scénario nominal	${DELAI}
	...	requirements=SSS_TOME10_REQ_056, SSS_TOME10_REQ_013
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
	Rejouer la séquence opérateur	requirements=SSS_TOME10_REQ_029,SSS_TOME10_REQ_102
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
	Provoquer le cas dégradé
	...	requirements=SSS_TOME10_REQ_037,SSS_TOME10_REQ_022
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 4
	Contrôler les journaux
	Lancer le scénario nominal
	...	requirements=SSS_TOME10_REQ_078, SSS_TOME10_REQ_024	timeout=30

Couper puis rétablir la liaison 5
	Lancer le scénario nominal
	...	requirements=SSS_TOME10_REQ_094, SSS_TOME10_REQ_039, SSS_TOME10_REQ_078, SSS_TOME10_REQ_022, SSS_TOME10_REQ_056	mode=nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
