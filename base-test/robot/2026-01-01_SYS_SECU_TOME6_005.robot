*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME6_005
...    @requirements: SSS_TOME6_REQ_131, SSS_TOME6_REQ_037, SSS_TOME6_REQ_049, SSS_TOME6_REQ_012,
...    SSS_TOME6_REQ_126, SSS_TOME6_REQ_095, SSS_TOME6_REQ_026, SSS_TOME6_REQ_116,
...    SSS_TOME6_REQ_137, SSS_TOME6_REQ_016
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME6_REQ_049
${exigences_cas_5}    SSS_TOME6_REQ_016

*** Test Cases ***
Lancer le scénario nominal 1
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME6_REQ_131,SSS_TOME6_REQ_037    retries=3
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 2
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_2},SSS_TOME6_REQ_012,SSS_TOME6_REQ_126,SSS_TOME6_REQ_131

Vérifier l'affichage de l'IHM 3
    Contrôler les journaux
    Rejouer la séquence opérateur    requirements=SSS_TOME6_REQ_095,SSS_TOME6_REQ_026

Contrôler les journaux 4
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=SSS_TOME6_REQ_116,SSS_TOME6_REQ_137    timeout=30

Provoquer le cas dégradé 5
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}

Lancer le scénario nominal 6
    Lancer le scénario nominal    requirements=SSS_TOME6_REQ_126,SSS_TOME6_REQ_037

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
