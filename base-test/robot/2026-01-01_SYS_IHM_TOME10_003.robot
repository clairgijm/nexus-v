*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME10_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_4}	SSS_TOME10_REQ_095
${exigences_cas_5}	SSS_TOME10_REQ_101 SSS_TOME10_REQ_073
${exigences_cas_7}	SSS_TOME10_REQ_045
${base_cas_10}	SSS_TOME10_REQ_088
${exigences_cas_10}	${base_cas_10}, SSS_TOME10_REQ_076

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: SSS_TOME10_REQ_035
	...	@author: C. Bernard
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 2
	Documentation	@requirements: SSS_TOME10_REQ_096 SSS_TOME10_REQ_045
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Contrôler les journaux
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 3
	Documentation	@requirements: SSS_TOME10_REQ_073
	...	@author: J. Martin
	...	@writingStatus: relu
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 4
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_4}
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison

Contrôler les journaux 5
	Documentation	@requirements: ${exigences_cas_5}
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 6
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME10_REQ_085
	Couper puis rétablir la liaison	${DELAI}

Provoquer le cas dégradé 7
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_7}
	...	@writingStatus: relu
	...	@comment: cas limite
	Lancer le scénario nominal
	Couper puis rétablir la liaison	${DELAI}

Rejouer la séquence opérateur 8
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME10_REQ_076
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Contrôler les journaux	${DELAI}
	Contrôler les journaux

Couper puis rétablir la liaison 9
	Documentation	@requirements: SSS_TOME10_REQ_016
	...	@author: C. Bernard
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé	${DELAI}
	Provoquer le cas dégradé
	Contrôler les journaux

Provoquer le cas dégradé 10
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Contrôler les journaux

Provoquer le cas dégradé 11
	Documentation	@requirements: SSS_TOME10_REQ_049
	...	@author: L. Petit
	...	@writingStatus: en cours
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
