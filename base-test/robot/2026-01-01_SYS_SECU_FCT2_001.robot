*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT2_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_4}	SSS_FCT2_REQ_085, SSS_FCT2_REQ_016
${exigences_cas_5}	SSS_FCT2_REQ_052
${exigences_cas_11}	SSS_FCT2_REQ_106
${exigences_cas_12}	SSS_FCT2_REQ_028

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT2_REQ_057 SSS_FCT2_REQ_121 SSS_FCT2_REQ_090 SSS_FCT2_REQ_028
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 2
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT2_REQ_090 SSS_FCT2_REQ_024 SSS_FCT2_REQ_137
	...	@writingStatus: relu
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_FCT2_REQ_137
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

Rejouer la séquence opérateur 4
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_4}
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Contrôler les journaux
	Couper puis rétablir la liaison	${DELAI}
	Provoquer le cas dégradé

Lancer le scénario nominal 5
	Documentation	@requirements: ${exigences_cas_5}
	Provoquer le cas dégradé
	Contrôler les journaux
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 6
	Documentation	@requirements: SSS_FCT2_REQ_042
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 7
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT2_REQ_071
	Lancer le scénario nominal
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 8
	Documentation	@requirements: SSS_FCT2_REQ_115
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 9
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT2_REQ_015
	Lancer le scénario nominal
	Lancer le scénario nominal

Rejouer la séquence opérateur 10
	Documentation	@requirements: SSS_FCT2_REQ_016
	...	@author: L. Petit
	...	@writingStatus: relu
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 11
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_11}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 12
	Documentation	@requirements: ${exigences_cas_12}
	Rejouer la séquence opérateur	${DELAI}
	Provoquer le cas dégradé	${DELAI}
	Lancer le scénario nominal	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
