*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME4_001
...    @requirements: SSS_TOME4_REQ_079, SSS_TOME4_REQ_037, ${exigences_cas_2}, SSS_TOME4_REQ_031,
...    SSS_TOME4_REQ_096, SSS_TOME4_REQ_012, ${exigences_cas_4}, SSS_TOME4_REQ_039,
...    SSS_TOME4_REQ_116, SSS_TOME4_REQ_061, SSS_TOME4_REQ_054, ${exigences_cas_6},
...    SSS_TOME4_REQ_043
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME4_REQ_072
${exigences_cas_4}    SSS_TOME4_REQ_029,SSS_TOME4_REQ_024,SSS_TOME4_REQ_072
${exigences_cas_6}    SSS_TOME4_REQ_054

*** Test Cases ***
Contrôler les journaux 1
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=SSS_TOME4_REQ_079,SSS_TOME4_REQ_037    timeout=30
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_2}, SSS_TOME4_REQ_031    timeout=30

Vérifier l'affichage de l'IHM 3
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME4_REQ_096, SSS_TOME4_REQ_012
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 4
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_4}

Vérifier l'affichage de l'IHM 5
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME4_REQ_039,SSS_TOME4_REQ_116,SSS_TOME4_REQ_061,SSS_TOME4_REQ_054

Provoquer le cas dégradé 6
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_6},SSS_TOME4_REQ_061    timeout=30

Rejouer la séquence opérateur 7
    Rejouer la séquence opérateur    requirements=SSS_TOME4_REQ_043, SSS_TOME4_REQ_012

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
