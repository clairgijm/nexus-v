*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME2_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME2_REQ_097
${exigences_cas_3}	SSS_TOME2_REQ_110
${exigences_cas_4}	SSS_TOME2_REQ_032
${exigences_cas_7}	SSS_TOME2_REQ_031
${exigences_cas_9}	SSS_TOME2_REQ_072

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_1}
	Contrôler les journaux
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME2_REQ_090
	Provoquer le cas dégradé

Couper puis rétablir la liaison 3
	Documentation	@requirements: ${exigences_cas_3}
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_4} SSS_TOME2_REQ_072
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal

Rejouer la séquence opérateur 5
	Documentation	@requirements: SSS_TOME2_REQ_052
	...	@author: J. Martin
	...	@writingStatus: brouillon
	Provoquer le cas dégradé	${DELAI}
	Lancer le scénario nominal
	Contrôler les journaux

Vérifier l'affichage de l'IHM 6
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@requirements: SSS_TOME2_REQ_121 SSS_TOME2_REQ_090
	Provoquer le cas dégradé	${DELAI}

Lancer le scénario nominal 7
	Documentation	@requirements: ${exigences_cas_7}
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 8
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME2_REQ_038
	...	@writingStatus: brouillon
	Provoquer le cas dégradé

Lancer le scénario nominal 9
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_9} SSS_TOME2_REQ_097
	...	@writingStatus: validé
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
