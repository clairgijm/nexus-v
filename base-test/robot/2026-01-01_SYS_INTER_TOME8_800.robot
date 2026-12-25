*** Settings ***
Documentation	@title: Fiche Robot du test SYS_INTER_TOME8_800
...	@author: L. Petit
...	@writingStatus: brouillon
...	@requirements: SSS_TOME8_REQ_034, ${exigences_cas_2}, SSS_TOME9_REQ_137, SSS_TOME9_REQ_098
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_2}	SSS_TOME9_REQ_098

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_034	retries=3

Lancer le scénario nominal 2
	Provoquer le cas dégradé	requirements=${exigences_cas_2}

Vérifier l'affichage de l'IHM 3
	Lancer le scénario nominal	requirements=SSS_TOME9_REQ_137, SSS_TOME9_REQ_098
	Couper puis rétablir la liaison	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
