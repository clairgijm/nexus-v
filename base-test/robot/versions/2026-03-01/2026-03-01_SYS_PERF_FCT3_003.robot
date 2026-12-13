*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_FCT3_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_4}	SSS_FCT3_REQ_123
${exigences_cas_9}	SSS_FCT3_REQ_125 SSS_FCT3_REQ_015
${base_cas_10}	SSS_FCT3_REQ_086
${exigences_cas_10}	${base_cas_10}, SSS_FCT3_REQ_048
${exigences_cas_11}	SSS_FCT3_REQ_128
${exigences_cas_12}	SSS_FCT3_REQ_034
${base_cas_14}	SSS_FCT3_REQ_143
${exigences_cas_14}	${base_cas_14}
${exigences_cas_18}	SSS_FCT3_REQ_006

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: M. Moreau
	...	@requirements: SSS_FCT3_REQ_135
	...	@writingStatus: en cours
	Provoquer le cas dégradé	${DELAI}

Couper puis rétablir la liaison 2
	Documentation	@requirements: SSS_FCT3_REQ_060 SSS_FCT3_REQ_123
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM

Contrôler les journaux 3
	Documentation	@requirements: SSS_FCT3_REQ_046
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_4}
	Couper puis rétablir la liaison
	Contrôler les journaux

Couper puis rétablir la liaison 5
	Documentation	@author: C. Bernard
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT3_REQ_139
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Contrôler les journaux 6
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT3_REQ_067 SSS_FCT3_REQ_122
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 7
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@requirements: SSS_FCT3_REQ_137
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Provoquer le cas dégradé 8
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT3_REQ_122
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Contrôler les journaux 9
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_9}
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal

Provoquer le cas dégradé 10
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_10}
	Couper puis rétablir la liaison

Lancer le scénario nominal 11
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_11}
	...	@writingStatus: brouillon
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 12
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_12}
	...	@comment: cas limite
	Couper puis rétablir la liaison	${DELAI}

Contrôler les journaux 13
	Documentation	@requirements: SSS_FCT3_REQ_048
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Contrôler les journaux

Provoquer le cas dégradé 14
	Documentation	@author: C. Bernard
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_14}
	...	@comment: dépend du simulateur
	Provoquer le cas dégradé
	Lancer le scénario nominal
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 15
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT3_REQ_015
	...	@writingStatus: en cours
	Rejouer la séquence opérateur

Provoquer le cas dégradé 16
	Documentation	@author: P. Durand
	...	@requirements: SSS_FCT3_REQ_113
	...	@writingStatus: en cours
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur	${DELAI}

Rejouer la séquence opérateur 17
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT3_REQ_005 SSS_FCT3_REQ_067
	...	@writingStatus: brouillon
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal	${DELAI}

Rejouer la séquence opérateur 18
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_18}
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
