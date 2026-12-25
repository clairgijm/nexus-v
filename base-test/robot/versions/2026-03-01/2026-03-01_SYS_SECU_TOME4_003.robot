*** Settings ***
Documentation	@title: Fiche Robot du test SYS_SECU_TOME4_003
...	@author: L. Petit
...	@writingStatus: validé
...	@comment: repris de la campagne V1
...	@requirements: ${exigences_cas_1}, SSS_TOME4_REQ_120, ${exigences_cas_2}, SSS_TOME4_REQ_131,
...	SSS_TOME4_REQ_055, SSS_TOME4_REQ_097, SSS_TOME4_REQ_105, SSS_TOME4_REQ_024,
...	SSS_TOME4_REQ_083, SSS_TOME4_REQ_027, SSS_TOME4_REQ_023
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_TOME4_REQ_018
${exigences_cas_2}	SSS_TOME4_REQ_078, SSS_TOME4_REQ_002
${exigences_cas_5}	SSS_TOME4_REQ_131, SSS_TOME4_REQ_083, SSS_TOME4_REQ_027

*** Test Cases ***
Provoquer le cas dégradé 1
	Provoquer le cas dégradé
	Lancer le scénario nominal	requirements=${exigences_cas_1}, SSS_TOME4_REQ_120	mode=nominal
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 2
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_2},SSS_TOME4_REQ_131	mode=nominal
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Provoquer le cas dégradé 3
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}
	...	requirements=SSS_TOME4_REQ_055, SSS_TOME4_REQ_097, SSS_TOME4_REQ_105, SSS_TOME4_REQ_120
	Lancer le scénario nominal

Lancer le scénario nominal 4
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison
	Lancer le scénario nominal
	...	requirements=SSS_TOME4_REQ_024, SSS_TOME4_REQ_105

Provoquer le cas dégradé 5
	Couper puis rétablir la liaison	requirements=${exigences_cas_5}
	Couper puis rétablir la liaison	${DELAI}

Rejouer la séquence opérateur 6
	Contrôler les journaux
	Couper puis rétablir la liaison	requirements=SSS_TOME4_REQ_027, SSS_TOME4_REQ_023

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
