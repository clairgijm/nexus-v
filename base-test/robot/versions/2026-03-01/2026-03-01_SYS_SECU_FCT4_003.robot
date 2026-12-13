*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT4_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_3}	SSS_FCT4_REQ_092 SSS_FCT4_REQ_135
${base_cas_5}	SSS_FCT4_REQ_074
${exigences_cas_5}	${base_cas_5}
${exigences_cas_6}	SSS_FCT4_REQ_077,SSS_FCT4_REQ_072

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_FCT4_REQ_018 SSS_FCT4_REQ_118 SSS_FCT4_REQ_111 SSS_FCT4_REQ_077
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison

Contrôler les journaux 2
	Documentation	@requirements: SSS_FCT4_REQ_068 SSS_FCT4_REQ_087 SSS_FCT4_REQ_037
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 3
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_3}
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 4
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_FCT4_REQ_056 SSS_FCT4_REQ_128 SSS_FCT4_REQ_118
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: ${exigences_cas_5} SSS_FCT4_REQ_081
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM	${DELAI}
	Couper puis rétablir la liaison	${DELAI}

Contrôler les journaux 6
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_6} SSS_FCT4_REQ_068 SSS_FCT4_REQ_092
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
