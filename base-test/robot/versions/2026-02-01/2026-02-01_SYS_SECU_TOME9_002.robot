*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME9_002
...    @author: C. Bernard
...    @writingStatus: validé
...    @comment: dépend du simulateur
...    @requirements: SSS_TOME9_REQ_088, SSS_TOME9_REQ_009, SSS_TOME9_REQ_075, SSS_TOME9_REQ_042,
...    SSS_TOME9_REQ_067, SSS_TOME9_REQ_052, SSS_TOME9_REQ_063, SSS_TOME9_REQ_081,
...    ${exigences_cas_8}, SSS_TOME9_REQ_072, SSS_TOME9_REQ_087, SSS_TOME9_REQ_077,
...    SSS_TOME9_REQ_092
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_4}    SSS_TOME9_REQ_075, SSS_TOME9_REQ_042
${exigences_cas_8}    SSS_TOME9_REQ_087
${exigences_cas_10}    SSS_TOME9_REQ_052
${exigences_cas_11}    SSS_TOME9_REQ_077
${exigences_cas_12}    SSS_TOME9_REQ_092

*** Test Cases ***
Lancer le scénario nominal 1
    Contrôler les journaux    requirements=SSS_TOME9_REQ_088
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 2
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_009,SSS_TOME9_REQ_075    mode=nominal

Provoquer le cas dégradé 3
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal    requirements=SSS_TOME9_REQ_042

Vérifier l'affichage de l'IHM 4
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_4}

Couper puis rétablir la liaison 5
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME9_REQ_067,SSS_TOME9_REQ_052
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Contrôler les journaux
    ...    requirements=SSS_TOME9_REQ_063

Lancer le scénario nominal 7
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=SSS_TOME9_REQ_081
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 8
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=${exigences_cas_8}

Rejouer la séquence opérateur 9
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME9_REQ_072    retries=3
    Contrôler les journaux

Rejouer la séquence opérateur 10
    Contrôler les journaux
    ...    requirements=${exigences_cas_10},SSS_TOME9_REQ_087

Contrôler les journaux 11
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_11}

Vérifier l'affichage de l'IHM 12
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur
    ...    requirements=${exigences_cas_12}    mode=nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
