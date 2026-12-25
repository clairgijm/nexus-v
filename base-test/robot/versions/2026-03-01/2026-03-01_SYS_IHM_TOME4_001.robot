*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME4_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_3}	SSS_TOME4_REQ_116,SSS_TOME4_REQ_037,SSS_TOME4_REQ_012,SSS_TOME4_REQ_054,SSS_TOME4_REQ_096

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: SSS_TOME4_REQ_061 SSS_TOME4_REQ_039 SSS_TOME4_REQ_031 SSS_TOME4_REQ_096 SSS_TOME4_REQ_037
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 2
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME4_REQ_043 SSS_TOME4_REQ_054 SSS_TOME4_REQ_029
	...	@writingStatus: validé
	Lancer le scénario nominal

Contrôler les journaux 3
	Documentation	@author: J. Martin
	...	@requirements: ${exigences_cas_3}
	...	@writingStatus: validé
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 4
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME4_REQ_072 SSS_TOME4_REQ_079 SSS_TOME4_REQ_024 SSS_TOME4_REQ_031
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal
