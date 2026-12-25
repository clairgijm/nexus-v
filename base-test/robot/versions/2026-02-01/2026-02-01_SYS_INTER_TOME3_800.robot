*** Settings ***
Documentation	@title: Fiche Robot du test SYS_INTER_TOME3_800
...	@requirements: SSS_TOME4_REQ_055, ${exigences_cas_2}, SSS_TOME3_REQ_099, SSS_TOME4_REQ_025,
...	${exigences_cas_4}, SSS_TOME4_REQ_088
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME4_REQ_055
${exigences_cas_2}	SSS_TOME4_REQ_061
${exigences_cas_4}	SSS_TOME4_REQ_025

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur
	...	requirements=${exigences_cas_1}

Provoquer le cas dégradé 2
	Contrôler les journaux
	...	requirements=${exigences_cas_2}

Lancer le scénario nominal 3
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME3_REQ_099, SSS_TOME4_REQ_025	timeout=30

Contrôler les journaux 4
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	requirements=${exigences_cas_4}	timeout=30

Rejouer la séquence opérateur 5
	Couper puis rétablir la liaison	requirements=SSS_TOME4_REQ_088,SSS_TOME3_REQ_099
	Vérifier l'affichage de l'IHM	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
