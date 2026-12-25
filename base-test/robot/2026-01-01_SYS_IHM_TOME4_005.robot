*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME4_005
...	@author: L. Petit
...	@writingStatus: validé
...	@requirements: SSS_TOME4_REQ_025, SSS_TOME4_REQ_080, ${exigences_cas_2}, SSS_TOME4_REQ_118,
...	SSS_TOME4_REQ_014, SSS_TOME4_REQ_136, SSS_TOME4_REQ_015, SSS_TOME4_REQ_036,
...	${exigences_cas_8}, SSS_TOME4_REQ_048, SSS_TOME4_REQ_092
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_2}	SSS_TOME4_REQ_080
${exigences_cas_8}	SSS_TOME4_REQ_035
${exigences_cas_9}	SSS_TOME4_REQ_048

*** Test Cases ***
Contrôler les journaux 1
	Rejouer la séquence opérateur	requirements=SSS_TOME4_REQ_025,SSS_TOME4_REQ_080	retries=3
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
	Couper puis rétablir la liaison
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé	requirements=${exigences_cas_2}

Contrôler les journaux 3
	Lancer le scénario nominal
	Contrôler les journaux
	Contrôler les journaux	requirements=SSS_TOME4_REQ_118

Contrôler les journaux 4
	Provoquer le cas dégradé
	Lancer le scénario nominal	requirements=SSS_TOME4_REQ_014,SSS_TOME4_REQ_025	mode=nominal
	Rejouer la séquence opérateur

Provoquer le cas dégradé 5
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM
	Contrôler les journaux	requirements=SSS_TOME4_REQ_136

Contrôler les journaux 6
	Contrôler les journaux	${DELAI}	requirements=SSS_TOME4_REQ_015, SSS_TOME4_REQ_118
	Provoquer le cas dégradé

Couper puis rétablir la liaison 7
	Lancer le scénario nominal	${DELAI}
	Contrôler les journaux	requirements=SSS_TOME4_REQ_036
	Rejouer la séquence opérateur

Lancer le scénario nominal 8
	Lancer le scénario nominal	requirements=${exigences_cas_8}

Rejouer la séquence opérateur 9
	Provoquer le cas dégradé
	Contrôler les journaux
	Couper puis rétablir la liaison	${DELAI}	requirements=${exigences_cas_9}

Contrôler les journaux 10
	Rejouer la séquence opérateur	requirements=SSS_TOME4_REQ_092

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
