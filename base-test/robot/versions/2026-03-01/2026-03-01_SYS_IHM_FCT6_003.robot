*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT6_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${base_cas_1}	SSS_FCT6_REQ_114
${exigences_cas_1}	${base_cas_1}
${exigences_cas_2}	SSS_FCT6_REQ_112, SSS_FCT6_REQ_046
${exigences_cas_3}	SSS_FCT6_REQ_023, SSS_FCT6_REQ_031, SSS_FCT6_REQ_034, SSS_FCT6_REQ_090, SSS_FCT6_REQ_059
${exigences_cas_4}	SSS_FCT6_REQ_073,SSS_FCT6_REQ_092

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_1} SSS_FCT6_REQ_020 SSS_FCT6_REQ_085 SSS_FCT6_REQ_090 SSS_FCT6_REQ_023 SSS_FCT6_REQ_038
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison	${DELAI}

Couper puis rétablir la liaison 2
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_2} SSS_FCT6_REQ_100 SSS_FCT6_REQ_038
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Provoquer le cas dégradé 3
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@comment: à rejouer après chaque livraison
	...	@requirements: ${exigences_cas_3}
	Lancer le scénario nominal
	Provoquer le cas dégradé

Couper puis rétablir la liaison 4
	Documentation	@author: P. Durand
	...	@requirements: ${exigences_cas_4} SSS_FCT6_REQ_059
	...	@writingStatus: relu
	Lancer le scénario nominal	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
