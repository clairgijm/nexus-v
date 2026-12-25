*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME1_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME2_REQ_140

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_1} SSS_TOME2_REQ_070
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

Lancer le scénario nominal 2
	Documentation	@requirements: SSS_TOME1_REQ_002 SSS_TOME2_REQ_008 SSS_TOME2_REQ_140
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
