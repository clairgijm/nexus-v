*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME1_002
...    @author: M. Moreau
...    @writingStatus: relu
...    @comment: à rejouer après chaque livraison
...    @requirements: SSS_TOME1_REQ_077, SSS_TOME1_REQ_131, SSS_TOME1_REQ_117, SSS_TOME1_REQ_128,
...    SSS_TOME1_REQ_127, SSS_TOME1_REQ_082, ${exigences_cas_6}, SSS_TOME1_REQ_135,
...    SSS_TOME1_REQ_100, SSS_TOME1_REQ_048, SSS_TOME1_REQ_071, SSS_TOME1_REQ_089
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME1_REQ_131
${exigences_cas_3}    SSS_TOME1_REQ_128
${exigences_cas_6}    SSS_TOME1_REQ_064,SSS_TOME1_REQ_089
${exigences_cas_9}    SSS_TOME1_REQ_117

*** Test Cases ***
Provoquer le cas dégradé 1
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=SSS_TOME1_REQ_077

Provoquer le cas dégradé 2
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2},SSS_TOME1_REQ_117

Vérifier l'affichage de l'IHM 3
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    requirements=${exigences_cas_3}

Rejouer la séquence opérateur 4
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    requirements=SSS_TOME1_REQ_127    retries=3

Provoquer le cas dégradé 5
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_082

Contrôler les journaux 6
    Contrôler les journaux
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_6}

Couper puis rétablir la liaison 7
    Contrôler les journaux
    ...    requirements=SSS_TOME1_REQ_135    timeout=30

Lancer le scénario nominal 8
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME1_REQ_100    timeout=30

Contrôler les journaux 9
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_9},SSS_TOME1_REQ_128

Couper puis rétablir la liaison 10
    Contrôler les journaux
    ...    requirements=SSS_TOME1_REQ_048    retries=3
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 11
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME1_REQ_071,SSS_TOME1_REQ_077

Lancer le scénario nominal 12
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME1_REQ_089
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
