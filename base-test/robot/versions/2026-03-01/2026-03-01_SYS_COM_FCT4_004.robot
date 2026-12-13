*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT4_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_FCT4_REQ_028
${exigences_cas_4}	SSS_FCT4_REQ_114
${exigences_cas_9}	SSS_FCT4_REQ_133
${exigences_cas_12}	SSS_FCT4_REQ_075,SSS_FCT4_REQ_060

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_1}
	...	@writingStatus: validé
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: SSS_FCT4_REQ_025
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 3
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT4_REQ_033
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 4
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_4}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 5
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT4_REQ_060
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

Contrôler les journaux 6
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT4_REQ_051
	Contrôler les journaux
	Provoquer le cas dégradé

Rejouer la séquence opérateur 7
	Documentation	@requirements: SSS_FCT4_REQ_118
	Contrôler les journaux
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 8
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT4_REQ_102 SSS_FCT4_REQ_118
	...	@writingStatus: en cours
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 9
	Documentation	@requirements: ${exigences_cas_9}
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM	${DELAI}

Couper puis rétablir la liaison 10
	Documentation	@author: C. Bernard
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	...	@requirements: SSS_FCT4_REQ_090
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 11
	Documentation	@requirements: SSS_FCT4_REQ_098 SSS_FCT4_REQ_090
	Vérifier l'affichage de l'IHM	${DELAI}
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 12
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_12} SSS_FCT4_REQ_114
	Lancer le scénario nominal
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
