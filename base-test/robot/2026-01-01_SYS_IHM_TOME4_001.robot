*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME4_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_5}	SSS_TOME4_REQ_043
${exigences_cas_6}	SSS_TOME4_REQ_037

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_TOME4_REQ_079 SSS_TOME4_REQ_054
	Vérifier l'affichage de l'IHM
	Contrôler les journaux

Provoquer le cas dégradé 2
	Documentation	@requirements: SSS_TOME4_REQ_024 SSS_TOME4_REQ_029 SSS_TOME4_REQ_054
	Provoquer le cas dégradé
	Lancer le scénario nominal

Lancer le scénario nominal 3
	Documentation	@requirements: SSS_TOME4_REQ_039 SSS_TOME4_REQ_012 SSS_TOME4_REQ_079
	...	@author: C. Bernard
	...	@writingStatus: en cours
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 4
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@requirements: SSS_TOME4_REQ_031 SSS_TOME4_REQ_061 SSS_TOME4_REQ_037
	Contrôler les journaux

Provoquer le cas dégradé 5
	Documentation	@requirements: ${exigences_cas_5}
	Contrôler les journaux

Contrôler les journaux 6
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_6} SSS_TOME4_REQ_072
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 7
	Documentation	@requirements: SSS_TOME4_REQ_116
	Contrôler les journaux

Contrôler les journaux 8
	Documentation	@requirements: SSS_TOME4_REQ_072
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Lancer le scénario nominal
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Lancer le scénario nominal 9
	Documentation	@requirements: SSS_TOME4_REQ_096
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
