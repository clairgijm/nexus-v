*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT3_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_FCT3_REQ_144,SSS_FCT3_REQ_039
${exigences_cas_4}	SSS_FCT3_REQ_021,SSS_FCT3_REQ_068,SSS_FCT3_REQ_122,SSS_FCT3_REQ_120

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@requirements: SSS_FCT3_REQ_015 SSS_FCT3_REQ_061 SSS_FCT3_REQ_133 SSS_FCT3_REQ_026
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: ${exigences_cas_2} SSS_FCT3_REQ_058 SSS_FCT3_REQ_023 SSS_FCT3_REQ_045 SSS_FCT3_REQ_015
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: à rejouer après chaque livraison
	Lancer le scénario nominal
	Rejouer la séquence opérateur	${DELAI}

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_FCT3_REQ_095 SSS_FCT3_REQ_120 SSS_FCT3_REQ_045 SSS_FCT3_REQ_122
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
	Documentation	@requirements: ${exigences_cas_4}
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
