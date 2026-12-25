*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME6_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME6_REQ_099, SSS_TOME7_REQ_086, SSS_TOME6_REQ_012, SSS_TOME7_REQ_013
${exigences_cas_2}	SSS_TOME7_REQ_013, SSS_TOME7_REQ_061, SSS_TOME6_REQ_012

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: ${exigences_cas_1}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 2
	Documentation	@requirements: ${exigences_cas_2}
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
