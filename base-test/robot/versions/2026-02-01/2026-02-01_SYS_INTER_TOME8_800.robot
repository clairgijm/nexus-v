*** Settings ***
Documentation	@title: Fiche Robot du test SYS_INTER_TOME8_800
...	@requirements: SSS_TOME8_REQ_034, SSS_TOME9_REQ_098, ${exigences_cas_2}, ${exigences_cas_3}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_TOME9_REQ_124
${exigences_cas_3}	SSS_TOME9_REQ_137

*** Test Cases ***
Contrôler les journaux 1
	Couper puis rétablir la liaison
	Provoquer le cas dégradé	${DELAI}	requirements=SSS_TOME8_REQ_034, SSS_TOME9_REQ_098

Provoquer le cas dégradé 2
	Contrôler les journaux
	...	requirements=${exigences_cas_2}

Provoquer le cas dégradé 3
	Provoquer le cas dégradé	${DELAI}
	Lancer le scénario nominal
	...	requirements=${exigences_cas_3}

Vérifier l'affichage de l'IHM 4
	Lancer le scénario nominal	requirements=SSS_TOME9_REQ_098	timeout=30
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
