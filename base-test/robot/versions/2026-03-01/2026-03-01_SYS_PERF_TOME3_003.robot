*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME3_003
...    @author: C. Bernard
...    @writingStatus: validé
...    @comment: à rejouer après chaque livraison
...    @requirements: ${exigences_cas_1}, SSS_TOME3_REQ_096, SSS_TOME3_REQ_006, SSS_TOME3_REQ_072,
...    SSS_TOME3_REQ_024, SSS_TOME3_REQ_111, SSS_TOME3_REQ_106, SSS_TOME3_REQ_107,
...    SSS_TOME3_REQ_033, SSS_TOME3_REQ_002, SSS_TOME3_REQ_086, SSS_TOME3_REQ_013,
...    SSS_TOME3_REQ_098, SSS_TOME3_REQ_104, SSS_TOME3_REQ_023, SSS_TOME3_REQ_018
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME3_REQ_059, SSS_TOME3_REQ_111
${exigences_cas_6}    SSS_TOME3_REQ_033
${exigences_cas_7}    SSS_TOME3_REQ_002

*** Test Cases ***
Provoquer le cas dégradé 1
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}    retries=3

Couper puis rétablir la liaison 2
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_096,SSS_TOME3_REQ_006    retries=3

Rejouer la séquence opérateur 3
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME3_REQ_072

Rejouer la séquence opérateur 4
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    ...    requirements=SSS_TOME3_REQ_024,SSS_TOME3_REQ_111

Contrôler les journaux 5
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME3_REQ_106, SSS_TOME3_REQ_107, SSS_TOME3_REQ_024

Contrôler les journaux 6
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    requirements=${exigences_cas_6}

Couper puis rétablir la liaison 7
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_7}, SSS_TOME3_REQ_086

Provoquer le cas dégradé 8
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME3_REQ_013

Vérifier l'affichage de l'IHM 9
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME3_REQ_098    retries=3

Rejouer la séquence opérateur 10
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME3_REQ_086
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 11
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    Contrôler les journaux    requirements=SSS_TOME3_REQ_104

Contrôler les journaux 12
    Contrôler les journaux    requirements=SSS_TOME3_REQ_023

Rejouer la séquence opérateur 13
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME3_REQ_107,SSS_TOME3_REQ_098

Contrôler les journaux 14
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME3_REQ_018

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
