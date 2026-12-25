*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME2_002
...	@author: M. Moreau
...	@writingStatus: validé
...	@requirements: ${exigences_cas_1}, ${exigences_cas_2}, SSS_TOME2_REQ_038, SSS_TOME2_REQ_031,
...	SSS_TOME2_REQ_072, SSS_TOME2_REQ_019, SSS_TOME2_REQ_097, SSS_TOME2_REQ_110,
...	${exigences_cas_7}, SSS_TOME2_REQ_121
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_TOME2_REQ_019, SSS_TOME2_REQ_110
${exigences_cas_2}	SSS_TOME2_REQ_032,SSS_TOME2_REQ_052,SSS_TOME2_REQ_038
${exigences_cas_3}	SSS_TOME2_REQ_038
${exigences_cas_6}	SSS_TOME2_REQ_097
${exigences_cas_7}	SSS_TOME2_REQ_090
${exigences_cas_8}	SSS_TOME2_REQ_121

*** Test Cases ***
Contrôler les journaux 1
	Rejouer la séquence opérateur	${DELAI}	requirements=${exigences_cas_1}	timeout=30
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 2
	Lancer le scénario nominal	requirements=${exigences_cas_2}

Vérifier l'affichage de l'IHM 3
	Provoquer le cas dégradé	requirements=${exigences_cas_3}

Provoquer le cas dégradé 4
	Couper puis rétablir la liaison	requirements=SSS_TOME2_REQ_031
	Couper puis rétablir la liaison

Contrôler les journaux 5
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME2_REQ_072, SSS_TOME2_REQ_019

Contrôler les journaux 6
	Contrôler les journaux	requirements=${exigences_cas_6}, SSS_TOME2_REQ_110	mode=nominal

Lancer le scénario nominal 7
	Provoquer le cas dégradé
	Lancer le scénario nominal
	...	requirements=${exigences_cas_7}

Vérifier l'affichage de l'IHM 8
	Rejouer la séquence opérateur	${DELAI}	requirements=${exigences_cas_8}	retries=3

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
