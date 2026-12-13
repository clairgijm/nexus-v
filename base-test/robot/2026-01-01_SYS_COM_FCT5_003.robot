*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT5_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_9}	SSS_FCT5_REQ_029
${exigences_cas_10}	SSS_FCT5_REQ_105
${exigences_cas_12}	SSS_FCT5_REQ_028, SSS_FCT5_REQ_001

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT5_REQ_102
	...	@writingStatus: en cours
	Rejouer la séquence opérateur
	Contrôler les journaux
	Rejouer la séquence opérateur

Contrôler les journaux 2
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT5_REQ_023 SSS_FCT5_REQ_035
	Lancer le scénario nominal
	Provoquer le cas dégradé

Couper puis rétablir la liaison 3
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: SSS_FCT5_REQ_036
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 4
	Documentation	@requirements: SSS_FCT5_REQ_115
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 5
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT5_REQ_106
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé
	Contrôler les journaux

Provoquer le cas dégradé 6
	Documentation	@requirements: SSS_FCT5_REQ_030
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 7
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT5_REQ_001
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Contrôler les journaux

Contrôler les journaux 8
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: SSS_FCT5_REQ_035
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur	${DELAI}

Lancer le scénario nominal 9
	Documentation	@requirements: ${exigences_cas_9}
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 10
	Documentation	@author: C. Bernard
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: validé
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 11
	Documentation	@requirements: SSS_FCT5_REQ_059 SSS_FCT5_REQ_102
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 12
	Documentation	@requirements: ${exigences_cas_12}
	Provoquer le cas dégradé
	Contrôler les journaux
	Couper puis rétablir la liaison	${DELAI}

Couper puis rétablir la liaison 13
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	...	@requirements: SSS_FCT5_REQ_079 SSS_FCT5_REQ_030
	Provoquer le cas dégradé
	Contrôler les journaux
	Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
