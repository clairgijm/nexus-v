*** Settings ***
Documentation	Fiche Robot du test SYS_SUP_FCT2_961.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT2_REQ_029
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_FCT2_REQ_126 SSS_FCT2_REQ_029
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
