*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SUP_TOME3_961
...    @author: L. Petit
...    @writingStatus: validé
...    @requirements: SSS_TOME3_REQ_033, ${exigences_cas_2}, SSS_TOME3_REQ_116, SSS_TOME3_REQ_072,
...    ${exigences_cas_5}, SSS_TOME3_REQ_035, SSS_TOME3_REQ_020, SSS_TOME3_REQ_057
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_2}    SSS_TOME3_REQ_057
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_3}    SSS_TOME3_REQ_116
${exigences_cas_5}    SSS_TOME3_REQ_013

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Lancer le scénario nominal
    Contrôler les journaux    requirements=SSS_TOME3_REQ_033

Rejouer la séquence opérateur 2
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_2}

Lancer le scénario nominal 3
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=${exigences_cas_3}

Couper puis rétablir la liaison 4
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_072

Contrôler les journaux 5
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    requirements=${exigences_cas_5}    retries=3

Contrôler les journaux 6
    Contrôler les journaux    requirements=SSS_TOME3_REQ_035
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Rejouer la séquence opérateur 7
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME3_REQ_020,SSS_TOME3_REQ_057,SSS_TOME3_REQ_072

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
